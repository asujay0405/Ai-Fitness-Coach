"""Forever Fit Training Studio. Streamlit 1.35, OpenCV and MediaPipe 0.10.

Four independently selected modes. No BiLSTM/scaler files are required.
All rep counts and angle ranges are computer-vision estimates, not
validated technique assessments.
"""
from pathlib import Path
import hashlib
import math
import os
import tempfile
import time

import cv2
import numpy as np
import streamlit as st
from smooth_tracking import SPECS, MovementTracker, joint_angle

# FOREVER_FIT_TRAINING_STUDIO_V1
ROOT = Path(__file__).resolve().parent
EXERCISES = ["Bicep Curl", "Squat", "Push Up", "Shoulder Press", "Pull Up"]

GUIDES = {
    "Bicep Curl": {
        "steps": ["Start with arms extended comfortably.", "Curl the weight upward in a controlled movement.", "Lower back to your starting position."],
        "focus": "Keep the upper arm relatively steady and avoid swinging.",
        "camera": "Side or three-quarter view; keep shoulder, elbow and wrist visible.",
    },
    "Squat": {
        "steps": ["Begin standing upright.", "Lower into a comfortable squat.", "Return to standing with control."],
        "focus": "Avoid rushing the movement or bouncing at the bottom.",
        "camera": "Side view; keep the hip, knee and ankle visible throughout.",
    },
    "Push Up": {
        "steps": ["Begin in your chosen push-up position.", "Lower your body with control.", "Press back to the starting position."],
        "focus": "For a standard push-up, try to maintain a consistent body alignment.",
        "camera": "Side view on a stable surface; keep shoulder, elbow, wrist, hip and ankle in view.",
    },
    "Shoulder Press": {
        "steps": ["Begin with elbows bent and hands near shoulder height.", "Press upward with control.", "Return to the starting position."],
        "focus": "Avoid excessive back arching and rapid, uncontrolled movements.",
        "camera": "Front or angled view; keep shoulder, elbow and wrist visible, including overhead.",
    },
    "Pull Up": {
        "steps": ["Begin from a controlled hanging position.", "Pull upward without swinging.", "Lower back with control."],
        "focus": "Avoid swinging for momentum; use an appropriate variation for your ability.",
        "camera": "Front or angled side view; keep shoulders, elbows and wrists visible.",
    },
}


def select_mode(mode):
    # These are practice modes, not concurrent capture sessions.
    cfg = st.session_state.get("workout_config")
    if isinstance(cfg, dict):
        cfg["training_active"] = False
        cfg["preview_mode"] = False
    st.session_state["live_camera_running"] = False
    st.session_state["studio_challenge_active"] = False
    old = st.session_state.get("studio_challenge_result")
    if isinstance(old, dict) and old.get("status") == "Running":
        old["status"] = "Stopped"
    st.session_state["studio_mode"] = mode


def training_studio_ui(voice_trainer_ui):
    st.header("⚡ Training Studio")
    modes = [
        ("Avatar Academy", "🤖 Avatar Academy", "Learn each movement with your 3D trainer."),
        ("AI Live Coach", "🎧 AI Live Coach", "Live camera, rep counting and voice guidance."),
        ("Form Lab", "🔬 Form Lab", "Review an uploaded workout video."),
        ("Fitness Challenge", "🏆 Fitness Challenge", "Try a short, configurable workout challenge."),
    ]
    if st.session_state.get("studio_mode") not in [m[0] for m in modes]:
        st.session_state["studio_mode"] = "Avatar Academy"

    active = st.session_state["studio_mode"]
    for i in (0, 2):
        cols = st.columns(2)
        for j, col in enumerate(cols):
            name, label, desc = modes[i+j]
            with col:
                with st.container(border=True):
                    st.button(label, key="studio_card_" + str(i+j),
                              type="primary" if active == name else "secondary",
                              use_container_width=True, on_click=select_mode, args=(name,))
                    st.caption(desc)

    st.divider()
    if active == "Avatar Academy":
        avatar_academy()
    elif active == "AI Live Coach":
        voice_trainer_ui(studio_live_only=True)
    elif active == "Form Lab":
        form_lab()
    else:
        fitness_challenge()


def avatar_academy():
    st.subheader("🤖 Avatar Academy")
    exercise = st.selectbox("Exercise", EXERCISES, key="academy_exercise")
    key = exercise.lower().replace(" ", "_")
    path = ROOT / "ai_demo_videos" / f"{key}_demo.mp4"
    video_col, guide_col = st.columns([3, 2])
    with video_col:
        if path.is_file():
            loop_video = st.checkbox("🔁 Loop video", value=True, key="academy_loop_video")
            st.video(str(path), loop=loop_video, autoplay=True, muted=True)
        else:
            st.warning(f"Avatar video not rendered yet: {path.name}")
            st.caption("Generate this exercise using generate_ai_demo_videos.py.")
    with guide_col:
        st.markdown("**How to perform**")
        for number, step in enumerate(GUIDES[exercise]["steps"], start=1):
            st.write(f"{number}. {step}")
        st.markdown("**Movement cue**")
        st.write(GUIDES[exercise]["focus"])
        st.markdown("**Camera setup**")
        st.write(GUIDES[exercise]["camera"])

    def coach():
        select_mode("AI Live Coach")
        # The existing trainer uses a persistent exercise_select widget.
        cfg = st.session_state.get("workout_config")
        if isinstance(cfg, dict):
            cfg["exercise"] = exercise
        st.session_state["exercise_select"] = exercise

    st.button("Try this with AI Live Coach", type="primary",
              key="academy_train", on_click=coach)


def resize_frame(frame, max_side=640):
    h, w = frame.shape[:2]
    scale = min(1.0, max_side / max(h, w))
    if scale < 1.0:
        frame = cv2.resize(frame, (max(1, int(w*scale)), max(1, int(h*scale))),
                           interpolation=cv2.INTER_AREA)
    return frame


def encode_frame(frame):
    ok, encoded = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 78])
    return encoded.tobytes() if ok else None


def make_pose():
    import mediapipe as mp
    return mp.solutions.pose.Pose(
        static_image_mode=False,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
        smooth_landmarks=True,
    )


class PoseCounter:
    """Same movement-cycle thresholds as the existing Smooth Tracker."""
    def __init__(self, exercise):
        self.exercise = exercise
        self.spec = SPECS[exercise]
        self.tracker = MovementTracker(self.spec)
        self.side = None
        self.last_seen = None

    def reset(self):
        self.tracker.reset()
        self.side = None
        self.last_seen = None

    def missing(self, timestamp):
        if self.last_seen is not None and timestamp - self.last_seen > 0.4:
            self.reset()
        return {"visible": False, "completed": False, "angle": None,
                "cue": "Move into view so the required joints are visible."}

    def process(self, pose, frame, timestamp, count_enabled=True):
        h, w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        detection = pose.process(rgb)
        if not detection.pose_landmarks:
            return self.missing(timestamp)

        lm = detection.pose_landmarks.landmark

        def visible(idx):
            p = lm[idx]
            return (p.visibility >= 0.65 and 0 <= p.x <= 1 and 0 <= p.y <= 1)

        available = [side for side in self.spec["sides"]
                     if all(visible(i) for i in side)]
        if not available:
            return self.missing(timestamp)

        if self.side not in available:
            self.side = max(available, key=lambda side: min(lm[i].visibility for i in side))
            self.tracker.reset()

        points = [(int(lm[i].x*w), int(lm[i].y*h)) for i in self.side]
        angle = joint_angle(points[0], points[1], points[2])

        if angle is None or not np.isfinite(angle):
            return self.missing(timestamp)
        if self.exercise == "Pull Up" and points[2][1] >= points[0][1]:
            return self.missing(timestamp)
        if self.exercise == "Shoulder Press" and points[2][1] > points[1][1] + 0.04*h:
            return self.missing(timestamp)

        links = [(0,1), (1,2)]
        if self.exercise == "Push Up":
            links.extend([(0,3), (3,4)])
        for a, b in links:
            cv2.line(frame, points[a], points[b], (235,180,90), 3, cv2.LINE_AA)
        for p in points:
            cv2.circle(frame, p, 5, (110,220,155), -1, cv2.LINE_AA)

        self.last_seen = timestamp
        completed = self.tracker.update(angle) if count_enabled else False
        smooth_angle = self.tracker.angle if count_enabled else angle
        stage = self.tracker.stage
        cue = self.spec["cues"][min(stage, len(self.spec["cues"])-1)]
        if self.exercise == "Push Up":
            alignment = joint_angle(points[0],points[3],points[4])
            if alignment is not None and alignment < 145:
                cue = "Body alignment is difficult to assess; check your side view."
        return {"visible": True, "completed": completed,
                "angle": float(smooth_angle), "cue": cue}


def analyze_video(data, filename, exercise, progress):
    # Do not keep the user's uploaded video on disk after analysis.
    suffix = Path(filename).suffix.lower()
    if suffix not in {".mp4", ".mov", ".avi", ".m4v"}:
        suffix = ".mp4"
    tmp = None
    cap = None
    pose = None
    counted = 0
    processed = 0
    visible = 0
    decoded = 0
    angles = []
    rep_seconds = []
    preview = None
    valid_preview = None
    analyzer = PoseCounter(exercise)
    max_seconds = 120
    try:
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as f:
            f.write(data)
            tmp = f.name
        cap = cv2.VideoCapture(tmp)
        if not cap.isOpened():
            raise ValueError("OpenCV could not open this video. Try a standard MP4 file.")
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        if not math.isfinite(fps) or fps < 1 or fps > 240:
            fps = 30.0
            approximate_timing = True
        else:
            approximate_timing = False
        raw_total = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        total = int(raw_total) if math.isfinite(raw_total) and raw_total > 0 else 0
        cap_frames = max(1, int(max_seconds * fps))
        expected = min(total, cap_frames) if total else cap_frames
        stride = max(1, int(math.ceil(fps / 15.0)))
        pose = make_pose()
        while decoded < cap_frames:
            ok, frame = cap.read()
            if not ok:
                break
            decoded += 1
            if (decoded - 1) % stride:
                continue
            processed += 1
            frame = resize_frame(frame)
            second = (decoded - 1) / fps
            reading = analyzer.process(pose, frame, second)
            if reading["visible"]:
                visible += 1
                angles.append(reading["angle"])
                if reading["completed"]:
                    counted += 1
                    rep_seconds.append(round(second, 2))
                if processed % 10 == 1 or valid_preview is None:
                    valid_preview = encode_frame(frame)
            if processed % 10 == 1 or preview is None:
                preview = encode_frame(frame)
            if processed % 10 == 0:
                progress.progress(min(0.99, decoded / max(1, expected)))
        if not decoded:
            raise ValueError("No readable frames were found in this video.")
        progress.progress(1.0)
        return {
            "file": Path(filename).name, "exercise": exercise,
            "reps": counted, "processed": processed, "visible": visible,
            "duration": round(decoded / fps, 1),
            "angle_min": round(min(angles),1) if angles else None,
            "angle_max": round(max(angles),1) if angles else None,
            "rep_seconds": rep_seconds,
            "preview": valid_preview or preview,
            "preview_tracked": valid_preview is not None,
            "truncated": decoded >= cap_frames and (not total or total > cap_frames),
            "approximate_timing": approximate_timing,
        }
    finally:
        if cap is not None:
            cap.release()
        if pose is not None:
            pose.close()
        if tmp:
            try:
                os.unlink(tmp)
            except OSError:
                pass


def report_text(report):
    visibility = 100 * report["visible"] / max(1, report["processed"])
    angle = ("Not available" if report["angle_min"] is None else
             f"{report['angle_min']:.1f}–{report['angle_max']:.1f} degrees")
    events = ", ".join(f"{second:.2f}s" for second in report["rep_seconds"]) or "None"
    return "\n".join([
        "FOREVER FIT — FORM LAB REPORT",
        f"File: {report['file']}",
        f"Exercise: {report['exercise']}",
        f"Video analyzed: {report['duration']} seconds",
        f"Estimated repetitions: {report['reps']}",
        f"Frames analyzed: {report['processed']}",
        f"Frames with required joints visible: {visibility:.1f}%",
        f"Observed joint angle range: {angle}",
        f"Completed rep positions in video: {events}",
        "Only first 120 seconds analyzed." if report["truncated"] else "Analysis finished.",
        "Frame timing is approximate." if report["approximate_timing"] else "",
        "These are camera-based estimates, not a validated assessment of form or safety.",
    ])


def form_lab():
    st.subheader("🔬 Form Lab")
    exercise = st.selectbox("Exercise performed in the video", EXERCISES, key="form_lab_exercise")
    st.caption(GUIDES[exercise]["camera"])
    uploaded = st.file_uploader("Upload a workout video", type=["mp4","mov","avi","m4v"],
                                key="form_lab_upload")
    if uploaded is None:
        st.info("Choose an exercise and upload a short clip to analyze its movement.")
        return
    data = uploaded.getvalue()
    if len(data) > 80 * 1024 * 1024:
        st.warning("Choose a video smaller than 80 MB.")
        return
    key = (hashlib.sha256(data).hexdigest(), exercise)
    st.caption(f"{uploaded.name} · {len(data)/1048576:.1f} MB · up to 120 seconds analyzed")
    if st.button("Analyze Video", type="primary", key="form_lab_analyze"):
        st.session_state.pop("form_lab_result", None)
        label = st.empty()
        label.info("Analyzing visible joints and complete movement cycles…")
        progress = st.progress(0.0)
        try:
            result = analyze_video(data, uploaded.name, exercise, progress)
            st.session_state["form_lab_result"] = {"key": key, "report": result}
            label.success("Analysis finished")
        except Exception as exc:
            label.empty()
            st.error(f"Unable to analyze video: {exc}")
        finally:
            progress.empty()

    stored = st.session_state.get("form_lab_result")
    if not stored or stored["key"] != key:
        return
    report = stored["report"]
    visibility = 100 * report["visible"] / max(1, report["processed"])
    a,b,c = st.columns(3)
    a.metric("Estimated reps", report["reps"])
    b.metric("Tracked frames", f"{visibility:.0f}%")
    c.metric("Observed angle range",
             "—" if report["angle_min"] is None else
             f"{report['angle_min']:.0f}–{report['angle_max']:.0f}°")
    if report["preview"]:
        st.image(report["preview"], use_column_width=True,
                 caption="Example tracked frame" if report["preview_tracked"] else "No trackable pose in preview")
    if report["visible"] == 0:
        st.warning("No required joints were reliably visible. Try a clearer view.")
    elif report["reps"] == 0:
        st.info("No complete movement cycles were detected in the analyzed frames.")
    if report["truncated"]:
        st.caption("Only the first 120 seconds were analyzed.")
    if report["rep_seconds"]:
        st.markdown("**Completed movement times**")
        st.write(", ".join(f"{t:.1f}s" for t in report["rep_seconds"]))
    st.caption("Camera-based estimates, not a validated assessment of exercise technique.")
    st.download_button("Download session report", report_text(report),
                       file_name="forever_fit_form_lab_report.txt", mime="text/plain",
                       key="form_lab_download")


def finish_challenge():
    st.session_state["studio_challenge_active"] = False
    result = st.session_state.get("studio_challenge_result")
    if result and result.get("status") == "Running":
        result["status"] = "Stopped"


def challenge_report(result):
    st.markdown("**Challenge summary**")
    a,b = st.columns(2)
    a.metric("Estimated reps", sum(result["counts"].values()))
    b.metric("Status", result["status"])
    rows = [{"Exercise": ex, "Estimated reps": n} for ex,n in result["counts"].items()]
    st.table(rows)
    if result["status"] == "Target reached":
        st.success("🏆 Challenge completed!")
    elif result["status"] == "Time completed":
        if sum(result["counts"].values()) > 0:
            st.success("🏆 Timed challenge finished!")
        else:
            st.info("The timer ended; no complete repetitions were detected.")
    st.caption("Practice session only; counts are not automatically added to your personal workout history.")


def run_challenge(sequence, duration, timed):
    cap = None
    pose = None
    result = {"status": "Running", "counts": {ex:0 for ex,_ in sequence}}
    st.session_state["studio_challenge_result"] = result
    st.session_state["studio_challenge_active"] = True
    stats = st.columns(3)
    exercise_box = stats[0].empty()
    rep_box = stats[1].empty()
    timer_box = stats[2].empty()
    status_box = st.empty()
    progress = st.progress(0.0)
    video_box = st.empty()
    target_total = sum(goal for _,goal in sequence if goal is not None)
    index = 0
    counter = PoseCounter(sequence[index][0])
    ready_at = time.monotonic() + 3
    start_at = ready_at
    deadline = start_at + duration
    next_frame = 0.0
    previous = None
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            result["status"] = "Camera unavailable"
            st.error("Camera unavailable. Check macOS camera permissions.")
            return result
        cap.set(cv2.CAP_PROP_FRAME_WIDTH,640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT,480)
        pose = make_pose()
        ready_at = time.monotonic() + 3
        start_at = ready_at
        deadline = start_at + duration
        while st.session_state.get("studio_challenge_active",False):
            now = time.monotonic()
            if now >= deadline:
                result["status"] = "Time completed" if timed else "Time ended"
                break
            ok, frame = cap.read()
            if not ok:
                result["status"] = "Camera interrupted"
                break
            now = time.monotonic()
            if now < next_frame:
                continue
            next_frame = now + 1/15
            frame = resize_frame(frame)
            exercise, goal = sequence[index]
            getting_ready = now < ready_at
            reading = counter.process(pose, frame, now, count_enabled=not getting_ready)
            if reading["completed"] and not getting_ready:
                result["counts"][exercise] += 1
            done = goal is not None and result["counts"][exercise] >= goal
            if done:
                if index == len(sequence)-1:
                    result["status"] = "Target reached"
                else:
                    index += 1
                    counter = PoseCounter(sequence[index][0])
                    ready_at = now + 5
            remaining = max(0, math.ceil(deadline-now))
            if getting_ready:
                hint = f"Get into position — {max(1,math.ceil(ready_at-now))}"
            elif done and result["status"] == "Running":
                hint = "Next exercise: " + sequence[index][0]
            else:
                hint = reading["cue"]
            display = (exercise, result["counts"][exercise], goal, remaining, hint)
            if display != previous:
                previous = display
                exercise_box.metric("Exercise", exercise)
                rep_box.metric("Reps", str(display[1]) if goal is None else f"{display[1]} / {goal}")
                timer_box.metric("Time left", f"{remaining//60}:{remaining%60:02d}")
                status_box.info(hint)
                ratio = (1-remaining/duration if timed else
                         sum(result["counts"].values())/max(1,target_total))
                progress.progress(max(0.0,min(1.0,ratio)))
            image = encode_frame(frame)
            if image:
                video_box.image(image, use_column_width=True)
            if result["status"] != "Running":
                break
        if result["status"] == "Running":
            result["status"] = "Stopped"
    except Exception as exc:
        result["status"] = "Interrupted"
        st.error(f"Challenge interrupted: {exc}")
    finally:
        st.session_state["studio_challenge_active"] = False
        if result["status"] == "Running":
            result["status"] = "Stopped"
        if cap is not None:
            cap.release()
        if pose is not None:
            pose.close()
    return result


def fitness_challenge():
    st.subheader("🏆 Fitness Challenge")
    preset = st.radio("Challenge type", ["Quick Strength", "60-Second Challenge", "Custom Challenge"],
                      key="studio_challenge_type", horizontal=True)
    if preset == "Quick Strength":
        sequence = [("Squat",5),("Push Up",5),("Bicep Curl",5)]
        duration = 180
        timed = False
        st.caption("5 squats → 5 push-ups → 5 curls. Up to 3 minutes, including repositioning.")
    else:
        exercise = st.selectbox("Choose exercise", EXERCISES, key="studio_challenge_exercise")
        st.caption(GUIDES[exercise]["camera"])
        if preset == "60-Second Challenge":
            sequence = [(exercise,None)]
            duration = 60
            timed = True
        else:
            target = st.number_input("Target repetitions", min_value=1,max_value=20,value=5,
                                     step=1,key="studio_challenge_target")
            duration = st.slider("Time limit (seconds)",20,180,60,step=10,
                                 key="studio_challenge_duration")
            sequence = [(exercise,int(target))]
            timed = False
    st.caption("Move at a comfortable pace. Stop any time; there is no need to rush.")
    left,right=st.columns(2)
    start = left.button("▶ Start Challenge",key="studio_challenge_start",
                        type="primary",use_container_width=True)
    right.button("⏹ Stop Challenge",key="studio_challenge_stop",
                 use_container_width=True,on_click=finish_challenge)
    if start:
        result = run_challenge(sequence,duration,timed)
        challenge_report(result)
    else:
        if st.session_state.get("studio_challenge_active",False):
            finish_challenge()
        result=st.session_state.get("studio_challenge_result")
        if result:
            challenge_report(result)
