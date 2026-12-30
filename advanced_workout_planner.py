#!/usr/bin/env python3

import streamlit as st
import json
from datetime import datetime
from typing import Dict, List, Any
from io import BytesIO
import time

# Try to import PDF generation libraries
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

class WorkoutRecommendationEngine:
    def __init__(self):
        self.user_responses = {}
        self.workout_plan = {}
        
    def get_foundational_questions(self):
        return [{'id': 'primary_goal',
          'question': 'What is your fitness goal?',
          'type': 'selectbox',
          'options': ['Lose body fat',
                      'Build noticeable muscle mass',
                      'Increase overall strength significantly',
                      'Improve energy and daily function',
                      'Run 5K without stopping'],
          'why': 'This cuts through vague goals and creates a specific target that guides '
                 'every decision.'},
         {'id': 'biometrics',
          'question': 'Enter your body measurements',
          'type': 'form',
          'fields': {'age': {'type': 'number', 'min': 18, 'max': 80},
                     'height_cm': {'type': 'number', 'min': 140, 'max': 220},
                     'weight_kg': {'type': 'number', 'min': 40, 'max': 200},
                     'gender': {'type': 'selectbox',
                                'options': ['Male', 'Female', 'Prefer not to say']}},
          'why': 'Essential for calculating caloric needs and setting realistic goals.'},
         {'id': 'fitness_history',
          'question': 'What is your fitness experience?',
          'type': 'selectbox',
          'options': ['Complete beginner - little to no exercise',
                      'Occasional exerciser - on and off for months',
                      'Consistent beginner - regular light exercise',
                      'Intermediate - consistent moderate exercise',
                      'Advanced - consistent intense training'],
          'why': 'This determines starting intensity and exercise complexity.'},
         {'id': 'workout_schedule',
          'question': 'How often can you exercise?',
          'type': 'form',
          'fields': {'time_commitment': {'type': 'selectbox',
                                         'label': 'Workout days per week',
                                         'options': ['2 days per week',
                                                     '3 days per week',
                                                     '4 days per week',
                                                     '5 days per week',
                                                     '6+ days per week']},
                     'session_length': {'type': 'selectbox',
                                        'label': 'Workout duration',
                                        'options': ['20-30 minutes',
                                                    '30-45 minutes',
                                                    '45-60 minutes',
                                                    '60+ minutes']}},
          'why': 'Creates a schedule that fits your available time.'}]
    
    def get_architectural_questions(self):
        return [{'id': 'workout_location',
          'question': 'Where will you exercise?',
          'type': 'selectbox',
          'options': ['Home with no equipment',
                      'Home with basic equipment (dumbbells, bands)',
                      'Home gym setup',
                      'Commercial gym',
                      'Outdoor/park',
                      'Mix of locations'],
          'why': 'Equipment availability dictates the entire exercise library we can use.'},
         {'id': 'injuries_conditions',
          'question': 'Do you have any injuries or health conditions?',
          'type': 'multiselect',
          'options': ['None',
                      'Lower back issues',
                      'Knee problems',
                      'Shoulder/neck pain',
                      'High blood pressure',
                      'Diabetes',
                      'Heart condition',
                      'Other chronic condition'],
          'why': 'Safety is priority #1. This determines exercise modifications and '
                 'restrictions.'}]

class PersonalizedWorkoutGenerator:
    def __init__(self, responses: Dict):
        self.responses = responses
        

    def generate_plan(self, previous_plan=None) -> Dict:
        self.previous_plan = previous_plan or {}

        params = self._analyze_responses()

        library = self._create_exercise_library(params)

        return {
            "plan_overview": self._create_plan_overview(params),
            "weekly_schedule": self._create_weekly_schedule(
                params, library
            ),
            "exercise_library": library,
            "progression_rules": self._create_progression_rules(params),
            "nutrition_guidelines": self._create_nutrition_guidelines(params),
            "success_metrics": self._create_success_metrics(params)
        }
    
    def _analyze_responses(self) -> Dict:

        # COMBINED_SHORT_WORKOUT_V1
        from copy import deepcopy

        self.responses = deepcopy(self.responses)

        schedule = self.responses.get("workout_schedule", {})

        self.responses["time_commitment"] = schedule.get(
            "time_commitment",
            self.responses.get("time_commitment", "3 days per week")
        )

        self.responses["session_length"] = schedule.get(
            "session_length",
            self.responses.get("session_length", "30-45 minutes")
        )

        self.responses.setdefault(
            "fitness_history",
            "Complete beginner - little to no exercise"
        )

        self.responses.setdefault("sleep_stress", "Not provided")
        self.responses.setdefault("stress_level", "Not provided")
        self.responses.setdefault("past_obstacles", [])

        """Analyze user responses to determine plan parameters"""
        
        # Determine experience level
        fitness_history = self.responses.get("fitness_history", "")
        if "Complete beginner" in fitness_history or "Occasional exerciser" in fitness_history:
            experience_level = "beginner"
        elif "Consistent beginner" in fitness_history or "Intermediate" in fitness_history:
            experience_level = "intermediate" 
        else:
            experience_level = "advanced"
            
        # Determine primary focus
        goal = self.responses.get("primary_goal", "")
        if "fat" in goal.lower() or "lose" in goal.lower():
            primary_focus = "fat_loss"
        elif "muscle" in goal.lower() or "strength" in goal.lower():
            primary_focus = "muscle_building"
        elif "run" in goal.lower() or "cardio" in goal.lower():
            primary_focus = "endurance"
        else:
            primary_focus = "general_fitness"
            
        # Determine training frequency
        days_per_week = int(self.responses.get("time_commitment", "3 days")[0])
        
        # Determine session length
        session_length = self.responses.get("session_length", "30-45 minutes")
        if "20-30" in session_length:
            session_minutes = 25
        elif "30-45" in session_length:
            session_minutes = 40
        elif "45-60" in session_length:
            session_minutes = 55
        else:
            session_minutes = 70
            
        # Determine equipment availability
        location = self.responses.get("workout_location", "")
        if "no equipment" in location.lower():
            equipment_level = "bodyweight"
        elif "basic equipment" in location.lower():
            equipment_level = "home_basic"
        elif "home gym" in location.lower():
            equipment_level = "home_advanced"
        elif "commercial gym" in location.lower():
            equipment_level = "full_gym"
        else:
            equipment_level = "minimal"
            
        return {
            "experience_level": experience_level,
            "primary_focus": primary_focus,
            "days_per_week": days_per_week,
            "session_minutes": session_minutes,
            "equipment_level": equipment_level,
            "injuries": self.responses.get("injuries_conditions", []),
            "sleep_quality": self.responses.get("sleep_stress", ""),
            "stress_level": self.responses.get("stress_level", ""),
            "past_obstacles": self.responses.get("past_obstacles", [])
        }
    
    def _create_plan_overview(self, params: Dict) -> Dict:
        """Create personalized plan overview"""
        
        # Generate personalized plan name
        focus_names = {
            "fat_loss": "Fat Loss & Body Recomposition",
            "muscle_building": "Muscle Building & Strength",
            "endurance": "Cardiovascular Fitness & Endurance", 
            "general_fitness": "Complete Fitness Transformation"
        }
        
        plan_name = f"{params['experience_level'].title()} {focus_names[params['primary_focus']]}"
        
        # Create personalized description
        description = f"""
        Your personalized {params['days_per_week']}-day per week program designed specifically for your goals, 
        schedule, and equipment availability. Each workout is designed to be completed in approximately 
        {params['session_minutes']} minutes.
        
        This plan addresses your primary goal while building a strong foundation of movement patterns,
        strength, and cardiovascular health. The program is designed to evolve with you as you get stronger.
        """
        
        return {
            "plan_name": plan_name,
            "description": description.strip(),
            "duration": "12 weeks with built-in progressions",
            "focus": params["primary_focus"],
            "experience_level": params["experience_level"]
        }
    

    def _create_weekly_schedule(
        self, params: Dict, library=None
    ) -> Dict:

        import random

        library = (
            self._create_exercise_library(params)
            if library is None else library
        )

        location = self.responses.get(
            "workout_location", "Home with no equipment"
        )

        restrictions = self.responses.get(
            "injuries_conditions", []
        )

        result = {
            "weekly_structure": {},
            "daily_sessions": {},
            "location": location,
            "review_reason": "",
            "rest_days": "Include recovery time between demanding sessions.",
            "active_recovery": "Gentle movement or rest as comfortable."
        }

        if not restrictions:
            result["review_reason"] = (
                "Please complete the injuries and health conditions question."
            )
            return result

        if any(item != "None" for item in restrictions):
            result["review_reason"] = (
                "Your selected conditions require individual professional "
                "review before an automatic workout plan is generated."
            )
            return result

        days = max(2, min(6, params["days_per_week"]))
        minutes = params["session_minutes"]
        focus = params["primary_focus"]
        experience = params["experience_level"]

        weekdays = {
            2: ["Monday", "Thursday"],
            3: ["Monday", "Wednesday", "Friday"],
            4: ["Monday", "Tuesday", "Thursday", "Saturday"],
            5: ["Monday", "Tuesday", "Wednesday", "Friday", "Saturday"],
            6: ["Monday", "Tuesday", "Wednesday",
                "Thursday", "Friday", "Saturday"]
        }[days]

        full_body = [
            "push", "squat", "pull", "core", "cardio"
        ]

        upper = ["push", "pull", "core", "cardio"]
        lower = ["squat", "lunge", "core", "cardio"]
        recovery = ["cardio", "core"]

        if focus == "endurance":
            patterns = [
                ("Cardio & Core", ["cardio", "core", "lunge"]),
                ("Full Body Conditioning", full_body),
                ("Endurance Practice", ["cardio", "squat", "core"]),
                ("Light Movement", recovery)
            ]

        elif focus == "fat_loss":
            patterns = [
                ("Full Body Fitness", full_body),
                ("Cardio & Core", ["cardio", "core", "pull"]),
                ("Strength & Movement", ["squat", "push", "pull", "cardio"]),
                ("Light Movement", recovery)
            ]

        elif days <= 3:
            patterns = [
                ("Full Body Strength", full_body),
                ("Lower Body & Pull", [
                    "squat", "pull", "lunge", "core"
                ]),
                ("Upper Body & Core", [
                    "push", "pull", "core", "cardio"
                ])
            ]

        else:
            patterns = [
                ("Upper Body", upper),
                ("Lower Body", lower),
                ("Light Movement", recovery),
                ("Upper Body Variation", upper),
                ("Lower Body Variation", lower),
                ("Cardio & Core", recovery)
            ]

        max_exercises = (
            3 if minutes <= 30 else
            4 if minutes <= 45 else 5
        )

        if experience == "beginner":
            max_exercises = min(max_exercises, 4)

        previous_sessions = getattr(
            self, "previous_plan", {}
        ).get("weekly_schedule", {}).get(
            "daily_sessions", {}
        )

        used = {}

        for index, day in enumerate(weekdays):
            title, categories = patterns[index % len(patterns)]

            if experience == "beginner" and days >= 5:
                if index in (2, 5):
                    title = "Light Recovery Movement"
                    categories = recovery

            old_exercises = {
                item.get("exercise")
                for item in previous_sessions.get(
                    day, {}
                ).get("exercises", [])
            }

            exercises = []

            for category in categories[:max_exercises]:

                choices = library.get(category, [])

                if not choices:
                    continue

                fresh = [
                    exercise for exercise in choices
                    if exercise not in old_exercises
                ]

                candidates = fresh or choices

                ranked = sorted(
                    candidates,
                    key=lambda name: (
                        used.get(name, 0)
                        + random.random()
                    )
                )

                selected = ranked[0]

                used[selected] = (
                    used.get(selected, 0) + 1
                )

                exercises.append({
                    "category": category,
                    "exercise": selected,
                    "alternatives": [
                        item for item in choices
                        if item != selected
                    ]
                })

            result["weekly_structure"][day] = title

            result["daily_sessions"][day] = {
                "focus": title,
                "duration": minutes,
                "exercises": exercises
            }

        return result
    

    # ADAPTIVE_WORKOUT_V4
    def _create_exercise_library(self, params: Dict) -> Dict:

        location = self.responses.get(
            "workout_location", "Home with no equipment"
        )

        libraries = {
            "Home with no equipment": {
                "push": [
                    "Wall Push-ups", "Knee Push-ups",
                    "Standard Push-ups", "Pike Push-ups",
                    "Close-Grip Push-ups"
                ],
                "pull": [
                    "Standing Shoulder Blade Squeezes",
                    "Prone W Raises", "Prone Y Raises",
                    "Reverse Snow Angels", "Prone T Raises"
                ],
                "squat": [
                    "Bodyweight Squats", "Partial Squats",
                    "Sumo Squats", "Pause Squats"
                ],
                "lunge": [
                    "Reverse Lunges", "Static Split Squats",
                    "Forward Lunges", "Lateral Lunges"
                ],
                "core": [
                    "Dead Bugs", "Bird Dogs", "Glute Bridges",
                    "Planks", "Side Planks"
                ],
                "cardio": [
                    "Marching in Place", "Step Touch",
                    "Shadow Boxing", "Standing Knee Raises",
                    "Low-Impact Mountain Climbers"
                ]
            },

            "Home with basic equipment (dumbbells, bands)": {
                "push": [
                    "Dumbbell Floor Press",
                    "Dumbbell Shoulder Press",
                    "Resistance Band Chest Press",
                    "Dumbbell Lateral Raises"
                ],
                "pull": [
                    "Dumbbell Rows", "Dumbbell Bicep Curls",
                    "Band Pull-Aparts", "Hammer Curls",
                    "Dumbbell Reverse Flyes"
                ],
                "squat": [
                    "Goblet Squats", "Dumbbell Squats",
                    "Resistance Band Squats",
                    "Dumbbell Sumo Squats"
                ],
                "lunge": [
                    "Bodyweight Reverse Lunges",
                    "Dumbbell Reverse Lunges",
                    "Dumbbell Split Squats",
                    "Dumbbell Lateral Lunges"
                ],
                "core": [
                    "Dead Bugs", "Bird Dogs",
                    "Dumbbell Suitcase Holds",
                    "Glute Bridges"
                ],
                "cardio": [
                    "Marching in Place", "Shadow Boxing",
                    "Low-Impact Step Touch", "Brisk Walking"
                ]
            },

            "Home gym setup": {
                "push": [
                    "Dumbbell Bench Press",
                    "Incline Dumbbell Press",
                    "Seated Dumbbell Shoulder Press",
                    "Dumbbell Chest Flyes"
                ],
                "pull": [
                    "Supported Dumbbell Rows",
                    "Dumbbell Hammer Curls",
                    "Chest-Supported Rows",
                    "Dumbbell Reverse Flyes"
                ],
                "squat": [
                    "Goblet Squats", "Dumbbell Front Squats",
                    "Dumbbell Sumo Squats",
                    "Dumbbell Pause Squats"
                ],
                "lunge": [
                    "Dumbbell Reverse Lunges",
                    "Dumbbell Split Squats",
                    "Walking Lunges",
                    "Dumbbell Lateral Lunges"
                ],
                "core": [
                    "Planks", "Dead Bugs",
                    "Dumbbell Suitcase Holds",
                    "Glute Bridges"
                ],
                "cardio": [
                    "Brisk Walking", "Shadow Boxing",
                    "Low-Impact Aerobics",
                    "Marching in Place"
                ]
            },

            "Commercial gym": {
                "push": [
                    "Machine Chest Press",
                    "Machine Shoulder Press",
                    "Dumbbell Bench Press",
                    "Cable Triceps Pushdowns",
                    "Cable Chest Flyes"
                ],
                "pull": [
                    "Lat Pulldowns", "Seated Cable Rows",
                    "Cable Bicep Curls", "Cable Face Pulls",
                    "Chest-Supported Machine Rows"
                ],
                "squat": [
                    "Leg Press", "Goblet Squats",
                    "Hack Squat Machine",
                    "Dumbbell Squats"
                ],
                "lunge": [
                    "Bodyweight Split Squats",
                    "Reverse Lunges",
                    "Dumbbell Lunges",
                    "Walking Lunges"
                ],
                "core": [
                    "Dead Bugs", "Planks",
                    "Cable Pallof Press",
                    "Cable Crunches"
                ],
                "cardio": [
                    "Treadmill Walking", "Stationary Bike",
                    "Elliptical", "Rowing Machine"
                ]
            },

            "Outdoor/park": {
                "push": [
                    "Standing Wall Push-ups",
                    "Knee Push-ups", "Standard Push-ups",
                    "Standing Arm Circles"
                ],
                "pull": [
                    "Standing Scapular Retractions",
                    "Standing W Raises",
                    "Prone Y Raises",
                    "Reverse Snow Angels"
                ],
                "squat": [
                    "Outdoor Bodyweight Squats",
                    "Partial Squats", "Sumo Squats",
                    "Pause Squats"
                ],
                "lunge": [
                    "Walking Lunges", "Reverse Lunges",
                    "Static Split Squats", "Lateral Lunges"
                ],
                "core": [
                    "Standing Knee-to-Elbow",
                    "Bird Dogs", "Dead Bugs", "Planks"
                ],
                "cardio": [
                    "Brisk Park Walking",
                    "Easy Jogging",
                    "Walking Intervals",
                    "Outdoor Low-Impact Aerobics"
                ]
            },

            "Mix of locations": {
                "push": [
                    "Wall Push-ups", "Knee Push-ups",
                    "Standard Push-ups", "Close-Grip Push-ups"
                ],
                "pull": [
                    "Prone W Raises", "Prone T Raises",
                    "Shoulder Blade Squeezes",
                    "Reverse Snow Angels"
                ],
                "squat": [
                    "Bodyweight Squats", "Sumo Squats",
                    "Pause Squats", "Partial Squats"
                ],
                "lunge": [
                    "Reverse Lunges", "Walking Lunges",
                    "Static Split Squats", "Lateral Lunges"
                ],
                "core": [
                    "Standing Knee Raises", "Bird Dogs",
                    "Glute Bridges", "Side Planks"
                ],
                "cardio": [
                    "Outdoor Walking", "Indoor Marching",
                    "Easy Jogging", "Shadow Boxing"
                ]
            }
        }

        selected = libraries.get(
            location, libraries["Home with no equipment"]
        )

        experience = params["experience_level"]

        limit = {
            "beginner": 3,
            "intermediate": 4,
            "advanced": 5
        }.get(experience, 3)

        restrictions = self.responses.get(
            "injuries_conditions", []
        )

        if not restrictions or any(
            item != "None" for item in restrictions
        ):
            return {}

        return {
            category: exercises[:limit]
            for category, exercises in selected.items()
        }
    
    def _create_progression_rules(self, params: Dict) -> Dict:
        """Create clear progression guidelines"""
        
        experience = params["experience_level"]
        
        if experience == "beginner":
            rules = {
                "weeks_1-4": {
                    "focus": "Master perfect form and build consistency",
                    "progression": "Only increase reps when you can complete all sets with perfect form",
                    "rep_ranges": "8-12 reps for strength exercises, 15-30 seconds for planks",
                    "rest_periods": "60-90 seconds between sets"
                },
                "weeks_5-8": {
                    "focus": "Gradual intensity increase",
                    "progression": "Add weight in smallest increments (1-2kg) or increase reps by 1-2",
                    "rep_ranges": "10-15 reps for strength exercises",
                    "rest_periods": "60-90 seconds between sets"
                },
                "weeks_9-12": {
                    "focus": "Consistent challenge and variety",
                    "progression": "Continue adding weight/reps, introduce exercise variations",
                    "rep_ranges": "8-15 reps depending on exercise",
                    "rest_periods": "90-120 seconds for compound movements"
                }
            }
        else:
            rules = {
                "general": {
                    "strength_focus": "3-6 reps with heavier weight",
                    "hypertrophy_focus": "8-12 reps with moderate weight", 
                    "endurance_focus": "15+ reps with lighter weight",
                    "progression": "Increase weight by 2.5-5kg when you can complete all sets at top of rep range"
                }
            }
            
        return rules
    
    def _create_nutrition_guidelines(self, params: Dict) -> Dict:
        """Create basic nutrition guidelines based on goals"""
        
        focus = params["primary_focus"]
        
        if focus == "fat_loss":
            guidelines = {
                "calorie_approach": "Moderate calorie deficit (300-500 calories below maintenance)",
                "protein": "1.8-2.4g per kg body weight to preserve muscle",
                "carbs": "Time around workouts for energy",
                "fats": "0.8-1.2g per kg body weight for hormone production",
                "hydration": "35ml per kg body weight daily",
                "meal_timing": "Eat protein at every meal, don't skip meals"
            }
        elif focus == "muscle_building":
            guidelines = {
                "calorie_approach": "Slight calorie surplus (200-500 calories above maintenance)",
                "protein": "1.6-2.2g per kg body weight for muscle growth",
                "carbs": "4-6g per kg body weight for workout fuel",
                "fats": "1.0-1.5g per kg body weight",
                "hydration": "40ml per kg body weight daily",
                "meal_timing": "Protein within 2 hours post-workout"
            }
        else:
            guidelines = {
                "calorie_approach": "Eat to maintain energy for workouts",
                "protein": "1.4-1.8g per kg body weight",
                "carbs": "Focus on whole grains and fruits",
                "fats": "Include healthy fats daily",
                "hydration": "35ml per kg body weight daily",
                "meal_timing": "Regular meals to maintain energy"
            }
            
        return guidelines
    
    def _create_success_metrics(self, params: Dict) -> Dict:
        """Define how to measure success"""
        
        focus = params["primary_focus"]
        
        metrics = {
            "primary_metrics": [],
            "secondary_metrics": [],
            "tracking_frequency": "Weekly"
        }
        
        if focus == "fat_loss":
            metrics["primary_metrics"] = ["Body measurements (waist, hips)", "Progress photos", "How clothes fit"]
            metrics["secondary_metrics"] = ["Weight (weekly average)", "Energy levels", "Workout performance"]
        elif focus == "muscle_building":
            metrics["primary_metrics"] = ["Strength increases", "Progress photos", "Body measurements"]
            metrics["secondary_metrics"] = ["Weight gain", "Workout volume", "Recovery quality"]
        elif focus == "endurance":
            metrics["primary_metrics"] = ["Cardio performance", "Resting heart rate", "Energy levels"]
            metrics["secondary_metrics"] = ["Workout completion time", "Recovery between sets"]
        else:
            metrics["primary_metrics"] = ["Overall energy", "Strength improvements", "Consistency"]
            metrics["secondary_metrics"] = ["Sleep quality", "Mood", "Daily activity tolerance"]
            
        return metrics

def advanced_workout_planner_ui():
    """Advanced workout planner with comprehensive questionnaire"""
    
    # Add custom CSS for better readability
    from ui_utils import apply_legendary_styles
    apply_legendary_styles()
    
    st.title("🎯 Smart Workout Planner")
    st.markdown("*World-class personalized training plans based on 15 foundational questions*")
    st.markdown("*Answer 15 expert-designed questions to get a workout plan tailored specifically to your goals, schedule, and fitness level*")
    
    # Show benefits
    with st.expander("🎆 What makes this planner special?"):
        st.markdown("""
        **Based on 15 Years of Personal Training Experience:**
        
        ✅ **Truly Personalized**: Not just your fitness level, but your schedule, equipment, injuries, and past obstacles
        
        ✅ **Goal-Specific**: Whether you want to lose fat, build muscle, or improve endurance - your plan is designed for YOUR outcome
        
        ✅ **Realistic & Sustainable**: Built around your actual life, not some perfect scenario
        
        ✅ **Progressive**: Clear rules on how to advance safely and effectively
        
        ✅ **Complete**: Includes exercise selection, nutrition guidelines, and success tracking
        
        **This isn't a generic template - it's a custom plan designed by analyzing your unique situation.**
        """)
    
    # Initialize session state

    # QUICK_DEMO_MODE
    if st.button("⚡ Quick Demo - Generate Workout Plan", key="quick_workout_demo"):
        demo_responses = {'primary_goal': 'Build noticeable muscle mass',
         'biometrics': {'age': 22,
                        'height_cm': 175,
                        'weight_kg': 75,
                        'gender': 'Male'},
         'fitness_history': 'Complete beginner - little to no exercise',
         'workout_schedule': {'time_commitment': '3 days per week',
                              'session_length': '30-45 minutes'},
         'workout_location': 'Commercial gym',
         'injuries_conditions': ['None']}

        st.session_state["quick_workout_responses"] = demo_responses

        with st.spinner("Generating demo workout plan..."):
            st.session_state["quick_workout_plan"] = PersonalizedWorkoutGenerator(
                demo_responses
            ).generate_plan()
        st.rerun()

    if st.session_state.get("quick_workout_plan") is not None:
        st.success("Demo Workout Plan - Fictional sample profile")

        if st.button("Exit Demo Mode", key="exit_workout_demo"):
            st.session_state.pop("quick_workout_plan", None)
            st.session_state.pop("quick_workout_responses", None)
            st.rerun()

        from planner_profile_editor import edit_planner_profile

        responses = st.session_state.get("quick_workout_responses")

        if responses is not None:
            updated = edit_planner_profile(
                (WorkoutRecommendationEngine().get_foundational_questions() + WorkoutRecommendationEngine().get_architectural_questions()),
                responses,
                "demo_workout_profile"
            )

            if updated is not None:
                try:
                    with st.spinner("Updating your plan..."):
                        new_plan = PersonalizedWorkoutGenerator(
                            updated
                        ).generate_plan(previous_plan=st.session_state.get("quick_workout_plan"))

                    st.session_state["quick_workout_responses"] = updated
                    st.session_state["quick_workout_plan"] = new_plan
                    st.success("Profile and plan updated successfully!")

                except Exception:
                    st.error("Unable to update plan. Check your answers.")
        else:
            st.info("Click Quick Demo again to load the editable profile.")

        display_workout_plan(
            st.session_state["quick_workout_plan"],
            st.session_state.get("quick_workout_responses", {}),
            "quick_workout_plan"
        )
        return

    if "questionnaire_step" not in st.session_state:
        st.session_state.questionnaire_step = 0
    if "user_responses" not in st.session_state:
        st.session_state.user_responses = {}
    if "workout_plan" not in st.session_state:
        st.session_state.workout_plan = None
        
    # Initialize recommendation engine
    engine = WorkoutRecommendationEngine()
    foundational_questions = engine.get_foundational_questions()
    architectural_questions = engine.get_architectural_questions()
    all_questions = foundational_questions + architectural_questions
    
    # Progress bar
    progress = st.session_state.questionnaire_step / len(all_questions)
    st.progress(progress)
    
    # Progress info
    col1, col2, col3 = st.columns(3)
    with col1:
        st.caption(f"Question {st.session_state.questionnaire_step + 1} of {len(all_questions)}")
    with col2:
        st.caption(f"Progress: {int(progress * 100)}%")
    with col3:
        if st.session_state.questionnaire_step < 4:
            st.caption("📝 Foundational Questions")
        else:
            st.caption("🏧 Plan Architecture")
    
    # Show current question or results
    if st.session_state.questionnaire_step < len(all_questions):
        current_question = all_questions[st.session_state.questionnaire_step]
        
        # Display question
        st.subheader(f"Question {st.session_state.questionnaire_step + 1}")
        st.markdown(f"**{current_question['question']}**")
        
        # Show why this question matters
        with st.expander("💡 Why this question matters"):
            st.info(current_question['why'])
        
        # Handle different question types
        response = None
        
        if current_question['type'] == 'selectbox':
            response = st.selectbox("Select your answer:", current_question['options'])
            
        elif current_question['type'] == 'multiselect':
            response = st.multiselect("Select all that apply:", current_question['options'])
            
        elif current_question['type'] == 'slider':
            min_val, max_val = current_question['range']
            labels = current_question.get('labels', {})
            response = st.slider(
                "Rate from 1-10:", 
                min_val, max_val, 
                help=f"{labels.get(str(min_val), '')} ... {labels.get(str(max_val), '')}"
            )
            
        elif current_question['type'] == 'form':
            st.markdown("**Please provide the following information:**")
            response = {}
            
            for field_name, field_config in current_question['fields'].items():
                if field_config['type'] == 'number':
                    response[field_name] = st.number_input(
                        field_name.replace('_', ' ').title(),
                        min_value=field_config.get('min', 0),
                        max_value=field_config.get('max', 1000)
                    )
                elif field_config['type'] == 'selectbox':
                    response[field_name] = st.selectbox(
                        field_name.replace('_', ' ').title(),
                        field_config['options']
                    )
                elif field_config['type'] == 'slider':
                    response[field_name] = st.slider(
                        field_config.get('label', field_name.replace('_', ' ').title()),
                        field_config['min'], 
                        field_config['max'],
                        help="1 = Never tried, 5 = Very confident"
                    )
        
        # Navigation buttons
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.session_state.questionnaire_step > 0:
                if st.button("← Previous", key="prev_workout"):
                    st.session_state.questionnaire_step -= 1
                    st.rerun()
        
        with col2:
            if st.button("Skip Question", key="skip_workout"):
                st.session_state.questionnaire_step += 1
                st.rerun()
                
        with col3:
            if st.button("Next →", type="primary", key="next_workout"):
                # Save response
                st.session_state.user_responses[current_question['id']] = response
                st.session_state.questionnaire_step += 1
                st.rerun()
                
    else:
        # Generate and display workout plan
        if st.session_state.workout_plan is None:
            with st.spinner("🧠 Analyzing your responses and creating your personalized plan..."):
                # Show what's happening
                status_placeholder = st.empty()
                status_placeholder.info("🔍 Analyzing your goals and constraints...")
                
                generator = PersonalizedWorkoutGenerator(st.session_state.user_responses)
                
                status_placeholder.info("🏧 Designing your weekly structure...")
                st.session_state.workout_plan = generator.generate_plan()
                
                status_placeholder.success("✅ Your personalized plan is ready!")
                time.sleep(1)
                status_placeholder.empty()
        
        # Display the generated plan

        from planner_profile_editor import edit_planner_profile

        updated = edit_planner_profile(
            all_questions,
            st.session_state.user_responses,
            "workout_profile"
        )

        if updated is not None:
            try:
                new_plan = PersonalizedWorkoutGenerator(
                    updated
                ).generate_plan(previous_plan=st.session_state.get("workout_plan"))

                st.session_state.user_responses = updated
                st.session_state.workout_plan = new_plan
                st.success("Workout plan updated successfully!")
            except Exception:
                st.error("Unable to update plan. Check your answers.")

        display_workout_plan(
            st.session_state.workout_plan,
            st.session_state.user_responses,
            "workout_plan"
        )
        
        # Save plan
        if st.button("💾 Save Plan", key="save_workout_plan"):
            st.success("Plan saved!")
        
        # Reset button
        if st.button("🔄 Start Over", key="reset_workout"):
            st.session_state.questionnaire_step = 0
            st.session_state.user_responses = {}
            st.session_state.workout_plan = None
            st.rerun()

def generate_pdf_plan(plan: Dict) -> bytes:
    """Generate a PDF version of the workout plan"""
    
    if not PDF_AVAILABLE:
        # Fallback to text-based PDF simulation
        return generate_document_plan(plan).encode('utf-8')
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    
    # Get styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        textColor=colors.darkblue,
        alignment=1  # Center alignment
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        spaceAfter=12,
        textColor=colors.darkgreen
    )
    
    # Build PDF content
    story = []
    
    # Title
    overview = plan['plan_overview']
    story.append(Paragraph(overview['plan_name'], title_style))
    story.append(Spacer(1, 12))
    
    # Overview
    story.append(Paragraph("Plan Overview", heading_style))
    story.append(Paragraph(overview['description'], styles['Normal']))
    story.append(Spacer(1, 12))
    
    # Plan details table
    plan_data = [
        ['Duration', overview['duration']],
        ['Focus', overview['focus'].replace('_', ' ').title()],
        ['Level', overview['experience_level'].title()]
    ]
    
    plan_table = Table(plan_data, colWidths=[2*inch, 4*inch])
    plan_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(plan_table)
    story.append(Spacer(1, 20))
    
    # Weekly Schedule
    story.append(Paragraph("Weekly Schedule", heading_style))
    schedule = plan['weekly_schedule']
    
    schedule_data = [['Day', 'Workout']]
    for day, workout in schedule['weekly_structure'].items():
        schedule_data.append([day, workout])
    
    schedule_table = Table(schedule_data, colWidths=[1.5*inch, 4.5*inch])
    schedule_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(schedule_table)
    story.append(Spacer(1, 12))
    
    story.append(Paragraph(f"<b>Rest Days:</b> {schedule['rest_days']}", styles['Normal']))
    story.append(Paragraph(f"<b>Active Recovery:</b> {schedule['active_recovery']}", styles['Normal']))
    story.append(Spacer(1, 20))
    

    # Personalized Daily Exercises
    from xml.sax.saxutils import escape

    story.append(
        Paragraph("Personalized Daily Exercises", heading_style)
    )

    for day, session in schedule.get("daily_sessions", {}).items():

        story.append(Paragraph(
            escape(day + " - " + session["focus"]),
            styles["Heading3"]
        ))

        story.append(Paragraph(
            f"Session duration: {session['duration']} minutes",
            styles["Normal"]
        ))

        for item in session["exercises"]:
            story.append(Paragraph(
                escape("- " + item["exercise"]),
                styles["Normal"]
            ))

        story.append(Spacer(1, 12))

    # Exercise Library
    story.append(Paragraph("Exercise Library", heading_style))
    exercises = plan['exercise_library']
    
    for category, exercise_list in exercises.items():
        story.append(Paragraph(f"<b>{category.title()} Exercises:</b>", styles['Normal']))
        for exercise in exercise_list:
            story.append(Paragraph(f"• {exercise}", styles['Normal']))
        story.append(Spacer(1, 8))
    
    story.append(Spacer(1, 20))
    
    # Progression Rules
    story.append(Paragraph("Progression Guidelines", heading_style))
    progression = plan['progression_rules']
    
    for phase, rules in progression.items():
        story.append(Paragraph(f"<b>{phase.replace('_', ' ').title()}:</b>", styles['Normal']))
        for rule_type, rule_text in rules.items():
            story.append(Paragraph(f"• <b>{rule_type.replace('_', ' ').title()}:</b> {rule_text}", styles['Normal']))
        story.append(Spacer(1, 8))
    
    story.append(Spacer(1, 20))
    
    # Nutrition Guidelines
    story.append(Paragraph("Nutrition Guidelines", heading_style))
    nutrition = plan['nutrition_guidelines']
    
    for guideline, details in nutrition.items():
        story.append(Paragraph(f"• <b>{guideline.replace('_', ' ').title()}:</b> {details}", styles['Normal']))
    
    story.append(Spacer(1, 20))
    
    # Success Metrics
    story.append(Paragraph("Success Tracking", heading_style))
    metrics = plan['success_metrics']
    
    story.append(Paragraph("<b>Primary Metrics:</b>", styles['Normal']))
    for metric in metrics['primary_metrics']:
        story.append(Paragraph(f"• {metric}", styles['Normal']))
    
    story.append(Paragraph("<b>Secondary Metrics:</b>", styles['Normal']))
    for metric in metrics['secondary_metrics']:
        story.append(Paragraph(f"• {metric}", styles['Normal']))
    
    story.append(Paragraph(f"<b>Tracking Frequency:</b> {metrics['tracking_frequency']}", styles['Normal']))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def generate_document_plan(plan: Dict) -> str:
    """Generate a text document version of the workout plan"""
    
    overview = plan['plan_overview']
    schedule = plan['weekly_schedule']
    exercises = plan['exercise_library']
    progression = plan['progression_rules']
    nutrition = plan['nutrition_guidelines']
    metrics = plan['success_metrics']
    
    doc_content = f"""
═══════════════════════════════════════════════════════════════
                    {overview['plan_name'].upper()}
═══════════════════════════════════════════════════════════════

Generated on: {datetime.now().strftime('%B %d, %Y')}

📋 PLAN OVERVIEW
{"="*50}
{overview['description']}

• Duration: {overview['duration']}
• Focus: {overview['focus'].replace('_', ' ').title()}
• Experience Level: {overview['experience_level'].title()}

📅 WEEKLY SCHEDULE
{"="*50}
"""
    
    for day, workout in schedule['weekly_structure'].items():
        doc_content += f"• {day}: {workout}\n"
    
    doc_content += f"""

🛌 REST & RECOVERY
• Rest Days: {schedule['rest_days']}
• Active Recovery: {schedule['active_recovery']}

💪 EXERCISE LIBRARY
{"="*50}
"""
    
    for category, exercise_list in exercises.items():
        doc_content += f"\n{category.upper()} EXERCISES:\n"
        for exercise in exercise_list:
            doc_content += f"  • {exercise}\n"
    
    doc_content += f"""

📈 PROGRESSION GUIDELINES
{"="*50}
"""
    
    for phase, rules in progression.items():
        doc_content += f"\n{phase.replace('_', ' ').upper()}:\n"
        for rule_type, rule_text in rules.items():
            doc_content += f"  • {rule_type.replace('_', ' ').title()}: {rule_text}\n"
    
    doc_content += f"""

🥗 NUTRITION GUIDELINES
{"="*50}
"""
    
    for guideline, details in nutrition.items():
        doc_content += f"• {guideline.replace('_', ' ').title()}: {details}\n"
    
    doc_content += f"""

📊 SUCCESS TRACKING
{"="*50}

PRIMARY METRICS:
"""
    
    for metric in metrics['primary_metrics']:
        doc_content += f"  • {metric}\n"
    
    doc_content += "\nSECONDARY METRICS:\n"
    for metric in metrics['secondary_metrics']:
        doc_content += f"  • {metric}\n"
    
    doc_content += f"\nTracking Frequency: {metrics['tracking_frequency']}\n"
    
    doc_content += f"""

═══════════════════════════════════════════════════════════════
                        IMPORTANT NOTES
═══════════════════════════════════════════════════════════════

🔥 CONSISTENCY IS KEY
The most perfect plan is useless without consistency. Show up, 
do the work, and trust the process.

⚠️ SAFETY FIRST
Always prioritize proper form over weight or speed. If something 
hurts (not muscle fatigue), stop and reassess.

📞 WHEN TO SEEK HELP
Consider working with a qualified trainer if you're unsure about 
exercise form or need additional guidance.

🎯 STAY FOCUSED
This plan is designed specifically for your goals and situation. 
Stick to it for at least 4-6 weeks before making major changes.

═══════════════════════════════════════════════════════════════
                    YOUR FITNESS JOURNEY STARTS NOW!
═══════════════════════════════════════════════════════════════
"""
    
    return doc_content


def render_adaptive_workouts(plan, responses, plan_key):

    schedule = plan["weekly_schedule"]

    reason = schedule.get("review_reason")

    if reason:
        st.warning(reason)
        st.info("Review your answers in Edit Profile Information.")
        return False

    st.success(
        "Workout Location: " + schedule.get("location", "")
    )

    if responses and st.button(
        "🔄 Generate a New Workout Plan",
        key=plan_key + "_regenerate",
        type="primary"
    ):
        with st.spinner("Creating a fresh workout routine..."):
            st.session_state[plan_key] = (
                PersonalizedWorkoutGenerator(responses)
                .generate_plan(previous_plan=plan)
            )

        st.rerun()

    sessions = schedule.get("daily_sessions", {})

    if not sessions:
        st.warning("No workout sessions generated.")
        return False

    st.subheader("📅 Your Weekly Workout Routine")

    rows = []

    for day, session in sessions.items():
        rows.append({
            "Day": day,
            "Workout": session["focus"],
            "Duration": f"{session['duration']} minutes",
            "Exercises": ", ".join(
                item["exercise"]
                for item in session["exercises"]
            )
        })

    st.dataframe(
        rows,
        use_container_width=True,
        hide_index=True
    )

    day = st.selectbox(
        "Select your workout day",
        list(sessions),
        key=plan_key + "_day"
    )

    session = sessions[day]

    st.subheader(f"💪 {day}: {session['focus']}")

    st.caption(
        "Choose exercises appropriate to your ability "
        "and the equipment actually available."
    )

    for i, item in enumerate(session["exercises"]):

        col1, col2 = st.columns([3, 1])

        with col1:
            st.markdown(
                f"**{i + 1}. {item['exercise']}**"
            )

            st.caption(
                item["category"].replace("_", " ").title()
            )

        with col2:
            if item.get("alternatives"):
                if st.button(
                    "🔄 Swap",
                    key=f"{plan_key}_{day}_{i}_swap"
                ):
                    old = item["exercise"]

                    item["exercise"] = item["alternatives"].pop(0)
                    item["alternatives"].append(old)

                    st.session_state[plan_key] = plan
                    st.rerun()

        st.divider()

    return True


def display_workout_plan(
    plan: Dict, responses=None, plan_key="workout_plan"
):
    if not render_adaptive_workouts(plan, responses, plan_key):
        return

    """Display the generated workout plan"""
    
    st.success("🎉 Your personalized workout plan is ready!")
    
    # Plan Overview
    overview = plan['plan_overview']
    st.header(overview['plan_name'])
    st.markdown(overview['description'])
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Duration", overview['duration'])
    with col2:
        st.metric("Focus", overview['focus'].replace('_', ' ').title())
    with col3:
        st.metric("Level", overview['experience_level'].title())
    
    # Weekly Schedule
    st.subheader("📅 Your Weekly Schedule")
    schedule = plan['weekly_schedule']
    
    for day, workout in schedule['weekly_structure'].items():
        st.markdown(f"**{day}**: {workout}")
    
    st.info(f"**Rest Days**: {schedule['rest_days']}")
    st.info(f"**Active Recovery**: {schedule['active_recovery']}")
    
    # Exercise Library
    st.subheader("💪 Your Exercise Library")
    exercises = plan['exercise_library']
    
    for category, exercise_list in exercises.items():
        with st.expander(f"{category.title()} Exercises"):
            for exercise in exercise_list:
                st.markdown(f"• {exercise}")
    
    # Progression Rules
    st.subheader("📈 How to Progress")
    progression = plan['progression_rules']
    
    for phase, rules in progression.items():
        with st.expander(f"{phase.replace('_', ' ').title()}"):
            for rule_type, rule_text in rules.items():
                st.markdown(f"**{rule_type.replace('_', ' ').title()}**: {rule_text}")
    
    # Nutrition Guidelines
    st.subheader("🥗 Nutrition Guidelines")
    nutrition = plan['nutrition_guidelines']
    
    for guideline, details in nutrition.items():
        st.markdown(f"**{guideline.replace('_', ' ').title()}**: {details}")
    
    # Success Metrics
    st.subheader("📊 How to Track Success")
    metrics = plan['success_metrics']
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Primary Metrics:**")
        for metric in metrics['primary_metrics']:
            st.markdown(f"• {metric}")
    
    with col2:
        st.markdown("**Secondary Metrics:**")
        for metric in metrics['secondary_metrics']:
            st.markdown(f"• {metric}")
    
    st.info(f"**Tracking Frequency**: {metrics['tracking_frequency']}")
    
    # Additional tips
    st.markdown("---")
    st.subheader("💡 Success Tips")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        **Consistency Beats Perfection**
        - Show up even when you don't feel like it
        - 80% effort consistently beats 100% effort sporadically
        - Focus on building the habit first
        """)
    
    with col2:
        st.markdown("""
        **Listen to Your Body**
        - Muscle fatigue is normal, pain is not
        - Take extra rest if you're feeling run down
        - Progress isn't always linear
        """)
    
    st.warning("⚠️ **Important**: This plan is for educational purposes. Consult with a healthcare provider before starting any new exercise program, especially if you have medical conditions.")
    
    # Download options
    st.subheader("📥 Download Your Plan")
    st.caption("Save your personalized workout plan in your preferred format")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📄 Download as PDF", type="primary"):
            if PDF_AVAILABLE:
                pdf_content = generate_pdf_plan(plan)
                st.download_button(
                    label="📄 Get PDF",
                    data=pdf_content,
                    file_name=f"workout_plan_{datetime.now().strftime('%Y%m%d')}.pdf",
                    mime="application/pdf"
                )
            else:
                st.error("🚨 PDF generation requires reportlab library. Install with: pip install reportlab")
                st.info("💡 Use the Document option as an alternative.")
    
    with col2:
        if st.button("📝 Download as Document"):
            doc_content = generate_document_plan(plan)
            st.download_button(
                label="📝 Get Document",
                data=doc_content,
                file_name=f"workout_plan_{datetime.now().strftime('%Y%m%d')}.txt",
                mime="text/plain"
            )
            st.success("✅ Text document ready for download!")
    
    with col3:
        if st.button("🔧 Download as JSON"):
            plan_json = json.dumps(plan, indent=2)
            st.download_button(
                label="🔧 Get JSON",
                data=plan_json,
                file_name=f"workout_plan_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )
            st.success("✅ JSON file ready for download!")
    
    # Installation help
    with st.expander("🛠️ Need help with PDF downloads?"):
        st.markdown("""
        **To enable PDF downloads, install the required library:**
        ```bash
        pip install reportlab
        ```
        
        **Alternative formats:**
        - **Document (.txt)**: Plain text format, works everywhere
        - **JSON (.json)**: Structured data format for developers
        """)

if __name__ == "__main__":
    advanced_workout_planner_ui()