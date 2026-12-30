
import cv2
import numpy as np
import streamlit as st
import time
import threading


SPECS = {
    "Bicep Curl": {
        "sides": [(11, 13, 15), (12, 14, 16)],
        "start": 145, "end": 75,
        "high_start": True,
        "cues": (
            "Extend your arm comfortably",
            "Curl your arm slowly",
            "Lower your arm with control"
        )
    },
    "Squat": {
        "sides": [(23, 25, 27), (24, 26, 28)],
        "start": 150, "end": 105,
        "high_start": True,
        "cues": (
            "Start in a standing position",
            "Lower into your squat",
            "Return to standing"
        )
    },
    "Push Up": {
        "sides": [(11, 13, 15, 23, 27),
                  (12, 14, 16, 24, 28)],
        "start": 150, "end": 100,
        "high_start": True,
        "cues": (
            "Begin in your plank position",
            "Lower with control",
            "Push back up"
        )
    },
    "Shoulder Press": {
        "sides": [(11, 13, 15), (12, 14, 16)],
        "start": 100, "end": 150,
        "high_start": False,
        "cues": (
            "Start with elbows bent",
            "Press upwards",
            "Lower with control"
        )
    },
    "Pull Up": {
        "sides": [(11, 13, 15), (12, 14, 16)],
        "start": 145, "end": 90,
        "high_start": True,
        "cues": (
            "Begin with arms extended",
            "Pull yourself upwards",
            "Lower with control"
        )
    }
}


def joint_angle(a, b, c):
    v1 = np.array(a, dtype=float) - b
    v2 = np.array(c, dtype=float) - b

    denominator = np.linalg.norm(v1) * np.linalg.norm(v2)

    if denominator < 0.0001:
        return None

    cosine = np.clip(np.dot(v1, v2) / denominator, -1, 1)

    return float(np.degrees(np.arccos(cosine)))


class MovementTracker:
    def __init__(self, spec):
        self.spec = spec
        self.reset()

    def reset(self):
        self.angle = None
        self.stage = 0
        self.last_zone = None
        self.stable_frames = 0

    def update(self, angle):
        # Smooth sudden changes between frames.
        if self.angle is None:
            self.angle = angle
        else:
            self.angle = 0.45 * angle + 0.55 * self.angle

        a = self.angle
        spec = self.spec

        if spec["high_start"]:
            start = a >= spec["start"]
            end = a <= spec["end"]
        else:
            start = a <= spec["start"]
            end = a >= spec["end"]

        zone = "start" if start else "end" if end else "middle"

        if zone == self.last_zone:
            self.stable_frames += 1
        else:
            self.last_zone = zone
            self.stable_frames = 1

        # Require two stable frames to reject jitter.
        if self.stable_frames < 2:
            return False

        if self.stage == 0 and start:
            self.stage = 1

        elif self.stage == 1 and end:
            self.stage = 2

        elif self.stage == 2 and start:
            self.stage = 1
            return True

        return False


def queue_voice(trainer, message):
    worker = getattr(trainer, "_smooth_voice_worker", None)

    if worker is not None and worker.is_alive():
        return

    worker = threading.Thread(
        target=trainer.speak,
        args=(message,),
        daemon=True
    )

    trainer._smooth_voice_worker = worker
    worker.start()


def render_smooth_training(
    trainer, exercise, reps, sets, voice_available
):

    config = st.session_state.workout_config

    from pathlib import Path

    training_source = st.session_state.get("training_source", "Live Camera")
    avatar_demo = training_source == "AI Avatar Demo"
    demo = training_source == "AI Avatar Demo"

    demo_path = (
        Path(__file__).resolve().parent
        / "ai_demo_videos"
        / f"{exercise.lower().replace(' ', '_')}_demo.mp4"
    )

    if demo and not demo_path.is_file():
        config["training_active"] = False
        st.error(f"Demo video missing: {demo_path.name}")
        return

    loop_demo = demo and st.session_state.get("demo_loop", False)

    if exercise not in SPECS:
        st.error("Exercise tracking is unavailable.")
        return

    if trainer.pose is None:
        st.error("MediaPipe pose detection is unavailable.")
        return

    spec = SPECS[exercise]
    tracker = MovementTracker(spec)


    if demo:
        st.subheader(f"🎬 {'AI Avatar Demo' if avatar_demo else 'AI Tracking Demo'} — {exercise}")
        st.caption("Code-generated animation • Experimental pose analysis" if avatar_demo else "Recorded exercise footage • Real-time AI analysis")
    else:
        st.subheader(f"🤖 Live Workout — {exercise}")


    if not demo:
        if exercise in ("Squat", "Push Up"):
            st.caption("Position your camera to show your full body.")
        else:
            st.caption("Keep your shoulders, elbows and wrists visible.")

    def stop_training():
        st.session_state.workout_config["training_active"] = False
        st.session_state.workout_config["preview_mode"] = False
        st.session_state["live_camera_running"] = False

    st.sidebar.button(
        "🛑 STOP TRAINING",
        key="sidebar_stop_training",
        type="primary",
        use_container_width=True,
        on_click=stop_training
    )

    st.button(
        "🛑 Stop Training",
        key="smooth_stop_workout",
        type="primary",
        use_container_width=True,
        on_click=stop_training
    )

    if not config["training_active"]:
        return

    c1, c2, c3 = st.columns(3)

    rep_box = c1.empty()
    set_box = c2.empty()
    tracking_box = c3.empty()

    feedback_box = st.empty()

    left, center, right = st.columns([1, 5, 1])
    camera_box = center.empty()

    st.caption(
        "Camera-based rep estimates and movement cues. "
        "Not a complete assessment of exercise form."
    )

    cap = cv2.VideoCapture(str(demo_path) if demo else 0)

    selected_side = None
    previous_display = None
    last_good_pose = 0
    next_frame_time = 0
    start_time = time.monotonic() - (3 if demo else 0)
    demo_frames = 0
    demo_repeats = 0

    def update_display(status, feedback):
        nonlocal previous_display

        values = (
            st.session_state.get("rep_count", 0),
            config["current_set"],
            status,
            feedback
        )

        if values == previous_display:
            return

        previous_display = values

        rep_box.metric("Reps", f"{values[0]}/{reps}")
        set_box.metric("Set", f"{values[1]}/{sets}")
        tracking_box.metric("Status", status)
        feedback_box.info(feedback)

    try:
        if not cap.isOpened():
            config["training_active"] = False
            st.error(
                "Unable to open demo video."
                if demo else
                "Camera unavailable. Check camera permissions."
            )
            return

        if demo:
            source_fps = cap.get(cv2.CAP_PROP_FPS)

            if not np.isfinite(source_fps) or source_fps <= 0:
                source_fps = 30

            frame_period = 1 / source_fps
            next_video_time = time.monotonic()

        else:
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            cap.set(cv2.CAP_PROP_FPS, 30)

        while config["training_active"]:
            if demo:
                delay = next_video_time - time.monotonic()

                if delay > 0:
                    time.sleep(delay)

                next_video_time = (
                    max(next_video_time, time.monotonic())
                    + frame_period
                )

            ok, frame = cap.read()

            if not ok:
                if demo:
                    if (
                        loop_demo
                        and demo_frames > 0
                        and demo_repeats < 4
                    ):
                        if cap.set(cv2.CAP_PROP_POS_FRAMES, 0):
                            tracker.reset()
                            selected_side = None
                            last_good_pose = 0
                            demo_repeats += 1
                            next_video_time = time.monotonic()
                            continue

                    config["training_active"] = False

                    detected = (
                        (config["current_set"] - 1) * reps
                        + st.session_state.get("rep_count", 0)
                    )

                    st.success(
                        f"Demo complete! "
                        f"{detected} repetitions detected."
                    )

                    break

                config["training_active"] = False
                st.error("Camera frame could not be read.")
                break

            if demo:
                demo_frames += 1

            now = time.monotonic()

            # Limit browser updates to a maximum of 15 FPS.
            if now < next_frame_time:
                continue

            next_frame_time = now + (1 / 15)

            h, w = frame.shape[:2]

            if max(w, h) > 640:
                scale = 640 / max(w, h)

                frame = cv2.resize(
                    frame,
                    (int(w * scale), int(h * scale))
                )

            h, w = frame.shape[:2]

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rgb.flags.writeable = False

            result = trainer.pose.process(rgb)

            status = "Waiting"
            feedback = "Move into camera view"

            if result.pose_landmarks:
                landmarks = result.pose_landmarks.landmark

                def visible(index):
                    lm = landmarks[index]
                    return (
                        lm.visibility >= 0.65
                        and 0 <= lm.x <= 1
                        and 0 <= lm.y <= 1
                    )

                available = [
                    side for side in spec["sides"]
                    if all(visible(i) for i in side)
                ]

                if available:
                    # Keep tracking the same visible side.
                    if selected_side not in available:
                        selected_side = max(
                            available,
                            key=lambda side: min(
                                landmarks[i].visibility
                                for i in side
                            )
                        )

                        tracker.reset()

                    points = [
                        (
                            int(landmarks[i].x * w),
                            int(landmarks[i].y * h)
                        )
                        for i in selected_side
                    ]

                    angle = joint_angle(
                        points[0], points[1], points[2]
                    )

                    valid_position = angle is not None

                    if exercise == "Pull Up":
                        valid_position = (
                            valid_position
                            and points[2][1] < points[0][1]
                        )

                    if exercise == "Shoulder Press":
                        valid_position = (
                            valid_position
                            and points[2][1] < points[1][1]
                            + 0.04 * h
                        )

                    # Draw only relevant exercise joints.
                    connections = [(0, 1), (1, 2)]

                    if exercise == "Push Up":
                        connections += [(0, 3), (3, 4)]

                    for a, b in connections:
                        cv2.line(
                            frame, points[a], points[b],
                            (230, 180, 90), 3, cv2.LINE_AA
                        )

                    for point in points:
                        cv2.circle(
                            frame, point, 5,
                            (120, 225, 160), -1
                        )

                    if valid_position:
                        last_good_pose = now
                        status = "Tracking"

                        if now - start_time >= 3:
                            completed = tracker.update(angle)
                            feedback = spec["cues"][tracker.stage]

                            if completed:
                                st.session_state.rep_count += 1

                                if voice_available:
                                    queue_voice(
                                        trainer,
                                        f"Rep {st.session_state.rep_count}"
                                    )

                                if st.session_state.rep_count >= reps:
                                    if config["current_set"] < sets:
                                        config["current_set"] += 1
                                        st.session_state.rep_count = 0
                                        tracker.reset()
                                        feedback = (
                                            "Set complete! "
                                            "Rest before continuing."
                                        )
                                    else:
                                        config["training_active"] = False
                                        feedback = "Workout complete!"
                        else:
                            status = "Get ready"
                            feedback = "Position yourself comfortably."

                        if exercise == "Push Up":
                            alignment = joint_angle(
                                points[0], points[3], points[4]
                            )

                            if alignment is not None and alignment < 145:
                                feedback = (
                                    "Try keeping your shoulders, "
                                    "hips and ankles aligned."
                                )
                    else:
                        feedback = "Adjust your position"

                else:
                    feedback = (
                        "Step back so the required "
                        "joints are visible"
                    )

            if now - last_good_pose > 0.4:
                tracker.reset()

            # Send only one compressed camera frame.
            success, jpeg = cv2.imencode(
                ".jpg",
                frame,
                [cv2.IMWRITE_JPEG_QUALITY, 75]
            )

            if success:
                camera_box.image(
                    jpeg.tobytes(),
                    use_column_width=True
                )

            update_display(status, feedback)

        if st.session_state.get("rep_count", 0) >= reps:
            if config["current_set"] >= sets:
                st.success("🎉 Workout completed!")

    finally:
        cap.release()
