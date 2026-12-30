#!/usr/bin/env python3

import streamlit as st
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any
import time
import random
import math

class DietRecommendationEngine:
    """Advanced diet recommendation system based on 6 essential questions"""
    
    def __init__(self):
        self.questions = self._get_essential_questions()
        
    def _get_essential_questions(self):
        return [{'id': 'primary_outcome',
          'section': 'Foundation & Core Objectives',
          'question': 'What is your fitness goal?',
          'type': 'selectbox',
          'options': ['I want to have stable energy all day',
                      'I want to reduce bloating and digestive issues',
                      'I need to fuel my workouts to build muscle',
                      'I need to manage my blood sugar',
                      'I want to improve my athletic performance',
                      'I want to lose body fat while maintaining muscle',
                      'I want to improve my overall health markers',
                      'I want to have better mental clarity and focus'],
          'why': 'This defines our target. Fueling for athletic performance is vastly '
                 'different from eating to improve digestive health.'},
         {'id': 'quantitative_baseline',
          'section': 'Foundation & Core Objectives',
          'question': 'Enter your body measurements',
          'type': 'form',
          'fields': {'height_cm': {'type': 'number',
                                   'min': 140,
                                   'max': 220,
                                   'label': 'Height (cm)'},
                     'weight_kg': {'type': 'number',
                                   'min': 40,
                                   'max': 200,
                                   'label': 'Weight (kg)'},
                     'age': {'type': 'number', 'min': 18, 'max': 80, 'label': 'Age'},
                     'biological_sex': {'type': 'selectbox',
                                        'options': ['Male', 'Female'],
                                        'label': 'Biological Sex'}},
          'why': 'These are non-negotiable data points for calculating your baseline '
                 'metabolic rate.'},
         {'id': 'activity_performance',
          'section': 'Lifestyle & Practical Realities',
          'question': 'How physically active are you?',
          'type': 'form',
          'fields': {'workout_frequency': {'type': 'selectbox',
                                           'options': ['No regular exercise',
                                                       '1-2 times per week',
                                                       '3-4 times per week',
                                                       '5-6 times per week',
                                                       'Daily'],
                                           'label': 'Workout frequency'},
                     'daily_activity': {'type': 'selectbox',
                                        'options': ['Desk job, mostly sedentary',
                                                    'Some walking/standing',
                                                    'Moderately active job',
                                                    'Very active job'],
                                        'label': 'Daily activity level'}},
          'why': 'Links nutrition to fitness plan. Need to calculate energy expenditure for '
                 'proper fueling.'},
         {'id': 'food_preferences',
          'section': 'Preferences & Fine-Tuning',
          'question': 'Select your dietary preference and optional favourites',
          'type': 'form',
          'fields': {'dietary_preference': {'type': 'selectbox',
                                            'label': 'Dietary Preference',
                                            'options': ['Vegetarian',
                                                        'Non-Vegetarian',
                                                        'Eggetarian',
                                                        'Vegan']},
                     'favorite_proteins': {'type': 'multiselect',
                                           'options': ['Chicken',
                                                       'Fish',
                                                       'Eggs',
                                                       'Greek yogurt',
                                                       'Beans/legumes',
                                                       'Tofu',
                                                       'Lean beef',
                                                       'Turkey',
                                                       'Paneer',
                                                       'Mutton',
                                                       'Soya chunks',
                                                       'Lentils',
                                                       'Chickpeas'],
                                           'label': 'Favourite proteins (optional)'},
                     'favorite_carbs': {'type': 'multiselect',
                                        'options': ['Rice',
                                                    'Oats',
                                                    'Quinoa',
                                                    'Sweet potatoes',
                                                    'Fruits',
                                                    'Whole grain bread',
                                                    'Pasta',
                                                    'Chapati',
                                                    'Ragi',
                                                    'Millets',
                                                    'Idli',
                                                    'Dosa',
                                                    'Poha',
                                                    'Upma'],
                                        'label': 'Favourite foods (optional)'},
                     'favorite_vegetables': {'type': 'multiselect',
                                             'options': ['Leafy greens',
                                                         'Broccoli',
                                                         'Bell peppers',
                                                         'Carrots',
                                                         'Tomatoes',
                                                         'Cucumber',
                                                         'Zucchini'],
                                             'label': 'Favourite vegetables (optional)'},
                     'disliked_foods': {'type': 'multiselect',
                                        'options': ['Fish',
                                                    'Eggs',
                                                    'Dairy',
                                                    'Spicy foods',
                                                    'Leafy greens',
                                                    'Beans',
                                                    'Nuts',
                                                    'Chicken',
                                                    'Mutton',
                                                    'Turkey',
                                                    'Tofu',
                                                    'None'],
                                        'label': 'Foods to avoid (optional)'}},
          'why': 'Sustainability is built on enjoyment. Build plan around foods you love.'},
         {'id': 'medical_conditions',
          'section': 'Foundation & Core Objectives',
          'question': 'Do you have any medical or dietary restrictions?',
          'type': 'multiselect',
          'options': ['None',
                      'Diabetes (Type 1 or 2)',
                      'PCOS',
                      'IBS or digestive issues',
                      'Thyroid issues',
                      'High cholesterol',
                      'Lactose intolerance',
                      'Gluten sensitivity/Celiac',
                      'Food allergies (nuts, shellfish, etc.)',
                      'Currently pregnant',
                      'Currently breastfeeding',
                      'Taking medications regularly',
                      'Taking supplements regularly',
                      'Other medical conditions'],
          'why': 'Most critical question for safety. Medical conditions require specific '
                 'nutritional protocols.'},
         {'id': 'meal_structure',
          'section': 'Preferences & Fine-Tuning',
          'question': 'How would you like your meal plan?',
          'type': 'form',
          'fields': {'meal_preference': {'type': 'selectbox',
                                         'options': ['3 larger meals',
                                                     '4 meals',
                                                     '5-6 smaller meals'],
                                         'label': 'Preferred meal structure'},
                     'breakfast_timing': {'type': 'selectbox',
                                          'options': ['Early (6-7am)',
                                                      'Mid-morning (8-9am)',
                                                      'Late morning (10-11am)'],
                                          'label': 'Breakfast preference'},
                     'weekly_budget': {'type': 'selectbox',
                                       'label': 'Food budget (optional)',
                                       'options': ['No preference',
                                                   'Low',
                                                   'Medium',
                                                   'High']},
                     'prep_time_daily': {'type': 'selectbox',
                                         'label': 'Daily cooking time (optional)',
                                         'options': ['No preference',
                                                     'Less than 15 minutes',
                                                     '15-30 minutes',
                                                     '30-60 minutes',
                                                     '1-2 hours',
                                                     '2+ hours']}},
          'why': "Tailors schedule to your body's natural hunger cues and preferences."}]

class MLNutritionEngine:
    """ML-powered nutrition optimization engine"""
    
    def __init__(self):
        self.recipe_database = {
            "breakfast": [
                {"name": "Greek Yogurt Bowl", "calories": 320, "protein": 25, "carbs": 35, "fat": 8, "prep_time": 5, "ingredients": ["Greek yogurt", "Berries", "Granola"]},
                {"name": "Scrambled Eggs with Spinach", "calories": 280, "protein": 22, "carbs": 8, "fat": 18, "prep_time": 8, "ingredients": ["Eggs", "Spinach", "Olive oil"]},
                {"name": "Overnight Oats", "calories": 350, "protein": 20, "carbs": 45, "fat": 10, "prep_time": 2, "ingredients": ["Oats", "Protein powder", "Almond milk"]}
            ],
            "lunch": [
                {"name": "Grilled Chicken Salad", "calories": 420, "protein": 35, "carbs": 15, "fat": 25, "prep_time": 15, "ingredients": ["Chicken breast", "Mixed greens", "Vegetables"]},
                {"name": "Quinoa Power Bowl", "calories": 450, "protein": 18, "carbs": 55, "fat": 16, "prep_time": 20, "ingredients": ["Quinoa", "Black beans", "Vegetables"]},
                {"name": "Turkey Wrap", "calories": 380, "protein": 28, "carbs": 35, "fat": 15, "prep_time": 5, "ingredients": ["Turkey", "Tortilla", "Hummus"]}
            ],
            "dinner": [
                {"name": "Baked Salmon", "calories": 480, "protein": 32, "carbs": 35, "fat": 22, "prep_time": 25, "ingredients": ["Salmon", "Sweet potato", "Broccoli"]},
                {"name": "Beef Stir-fry", "calories": 420, "protein": 30, "carbs": 25, "fat": 20, "prep_time": 15, "ingredients": ["Lean beef", "Vegetables", "Rice"]},
                {"name": "Chicken Curry", "calories": 390, "protein": 28, "carbs": 30, "fat": 18, "prep_time": 30, "ingredients": ["Chicken", "Curry spices", "Vegetables"]}
            ]
        }
    


    # ADAPTIVE_DIET_ENGINE

    # DIVERSE_MEAL_ENGINE_V3
    def generate_meal_recommendations(
        self, target_calories, meal_type,
        analysis=None, target_protein=0
    ):
        analysis = analysis or {}
        preferences = analysis.get("food_preferences", {})
        cultural = analysis.get("social_context", {}).get(
            "cultural_dietary", []
        )
        medical = analysis.get("medical_conditions", [])

        preference = preferences.get(
            "dietary_preference", "Non-Vegetarian"
        )

        if "Vegan" in cultural:
            preference = "Vegan"
        elif "Vegetarian" in cultural and preference != "Vegan":
            preference = "Vegetarian"

        if any(
            any(word in x.lower() for word in [
                "allerg", "gluten", "celiac", "pregnant",
                "breastfeeding", "diabetes", "ibs",
                "pcos", "thyroid", "cholesterol", "medication", "other medical"
            ])
            for x in medical
        ):
            return []

        if any(x in cultural for x in ["Halal", "Kosher", "Other"]):
            return []

        # Name, ingredients, calories, protein, carbs,
        # fat, preparation minutes, dietary category, cost tier.
        proteins = [
            ("Grilled Chicken", ["Chicken"], 210, 32, 0, 9, 20, "meat", 2),
            ("Chicken Curry", ["Chicken", "Curry spices"], 240, 28, 8, 11, 30, "meat", 2),
            ("Chicken Tikka", ["Chicken", "Yogurt", "Spices"], 220, 30, 5, 9, 25, "meat", 2),
            ("Fish Curry", ["Fish", "Curry spices"], 220, 26, 6, 10, 25, "meat", 2),
            ("Grilled Fish", ["Fish"], 190, 28, 0, 8, 20, "meat", 2),
            ("Baked Salmon", ["Salmon"], 240, 27, 0, 14, 25, "meat", 3),
            ("Mutton Curry", ["Mutton", "Curry spices"], 280, 25, 6, 17, 40, "meat", 3),
            ("Turkey Roast", ["Turkey"], 190, 30, 0, 7, 25, "meat", 3),
            ("Egg Bhurji", ["Eggs", "Tomatoes"], 210, 15, 5, 14, 12, "egg", 1),
            ("Boiled Eggs", ["Eggs"], 155, 13, 1, 11, 10, "egg", 1),
            ("Egg Curry", ["Eggs", "Curry spices"], 230, 15, 8, 15, 20, "egg", 1),
            ("Vegetable Omelette", ["Eggs", "Spinach"], 200, 15, 5, 13, 10, "egg", 1),
            ("Paneer Bhurji", ["Paneer", "Tomatoes"], 260, 18, 8, 18, 15, "dairy", 2),
            ("Grilled Paneer", ["Paneer"], 250, 18, 4, 19, 15, "dairy", 2),
            ("Greek Yogurt", ["Greek yogurt"], 130, 18, 9, 2, 2, "dairy", 2),
            ("Dal Tadka", ["Lentils", "Spices"], 190, 12, 28, 4, 25, "plant", 1),
            ("Chana Masala", ["Chickpeas", "Curry spices"], 230, 12, 35, 5, 25, "plant", 1),
            ("Rajma Curry", ["Kidney beans", "Curry spices"], 220, 13, 34, 4, 30, "plant", 1),
            ("Tofu Stir Fry", ["Tofu", "Vegetables"], 180, 18, 8, 9, 15, "plant", 2),
            ("Soya Chunks Curry", ["Soya chunks", "Curry spices"], 220, 28, 15, 5, 20, "plant", 1),
            ("Moong Dal", ["Moong lentils"], 180, 12, 30, 2, 20, "plant", 1),
            ("Sprouted Moong", ["Cooked moong sprouts"], 130, 10, 20, 1, 10, "plant", 1),
            ("Black Bean Salad", ["Black beans", "Tomatoes"], 180, 11, 30, 2, 10, "plant", 1),
            ("Tofu Scramble", ["Tofu", "Spinach"], 190, 18, 7, 10, 12, "plant", 2)
        ]

        carbs = [
            ("Steamed Rice", ["Rice"], 205, 4, 45, 0, 15, "plant", 1),
            ("Brown Rice", ["Brown rice"], 215, 5, 45, 2, 25, "plant", 1),
            ("Chapati", ["Whole wheat flour"], 200, 6, 40, 2, 15, "plant", 1),
            ("Ragi Mudde", ["Ragi flour"], 200, 5, 42, 1, 15, "plant", 1),
            ("Quinoa", ["Quinoa"], 220, 8, 39, 4, 20, "plant", 2),
            ("Sweet Potato", ["Sweet potato"], 180, 3, 41, 0, 15, "plant", 1),
            ("Millet Rice", ["Millets"], 210, 6, 42, 2, 20, "plant", 1),
            ("Whole Wheat Toast", ["Whole wheat bread"], 160, 6, 28, 2, 3, "plant", 1),
            ("Vegetable Poha", ["Rice flakes", "Peas"], 220, 5, 40, 5, 15, "plant", 1),
            ("Oats", ["Oats"], 180, 6, 30, 4, 5, "plant", 1),
            ("Idli", ["Rice", "Lentils"], 180, 6, 36, 1, 15, "plant", 1),
            ("Plain Dosa", ["Rice", "Lentils", "Oil"], 220, 5, 36, 6, 10, "plant", 1),
            ("Upma", ["Semolina", "Vegetables"], 230, 6, 40, 6, 15, "plant", 1),
            ("Whole Wheat Pasta", ["Whole wheat pasta"], 210, 8, 40, 2, 15, "plant", 2)
        ]

        sides = [
            ("Cucumber Salad", ["Cucumber", "Tomatoes"], 40, 2, 8, 0, 5, "plant", 1),
            ("Sauteed Spinach", ["Spinach", "Oil"], 70, 3, 5, 5, 8, "plant", 1),
            ("Mixed Vegetables", ["Carrots", "Beans", "Peas"], 90, 4, 16, 1, 10, "plant", 1),
            ("Broccoli", ["Broccoli"], 50, 4, 9, 0, 8, "plant", 2),
            ("Carrot Salad", ["Carrots", "Lemon"], 45, 1, 10, 0, 5, "plant", 1),
            ("Tomato Salad", ["Tomatoes"], 35, 2, 7, 0, 5, "plant", 1),
            ("Banana", ["Banana"], 105, 1, 27, 0, 1, "plant", 1),
            ("Apple", ["Apple"], 95, 0, 25, 0, 1, "plant", 1),
            ("Curd", ["Curd"], 90, 5, 7, 5, 1, "dairy", 1),
            ("Papaya", ["Papaya"], 60, 1, 15, 0, 2, "plant", 1)
        ]

        allowed = {
            "Vegetarian": {"plant", "dairy"},
            "Vegan": {"plant"},
            "Eggetarian": {"plant", "dairy", "egg"},
            "Non-Vegetarian": {"plant", "dairy", "egg", "meat"}
        }.get(preference, {"plant"})

        favorites = (
            preferences.get("favorite_proteins", []) +
            preferences.get("favorite_carbs", []) +
            preferences.get("favorite_vegetables", [])
        )

        aliases = {
            "fish": ["fish", "salmon"],
            "dairy": ["milk", "yogurt", "paneer", "curd", "cheese"],
            "beans/legumes": ["beans", "lentils", "chickpeas", "moong"],
            "beans": ["beans", "lentils", "chickpeas", "moong"],
            "nuts": ["almond", "peanut", "cashew", "nuts"],
            "leafy greens": ["spinach", "greens"],
            "fruits": ["apple", "banana", "papaya"],
            "spicy foods": ["curry", "spices"],
            "sweet potatoes": ["sweet potato"],
            "whole grain bread": ["whole wheat bread"]
        }

        def matches(text, item):
            return any(
                word in text
                for word in aliases.get(item.lower(), [item.lower()])
            )

        blocked = [
            x for x in preferences.get("disliked_foods", [])
            if x != "None"
        ]

        if "Lactose intolerance" in medical:
            blocked.append("Dairy")

        def eligible(item):
            text = " ".join(item[1]).lower()
            return (
                item[7] in allowed
                and not any(matches(text, x) for x in blocked)
            )

        proteins = [x for x in proteins if eligible(x)]
        carbs = [x for x in carbs if eligible(x)]
        sides = [x for x in sides if eligible(x)]

        category = "snack" if meal_type.startswith("snack") else meal_type

        if category == "breakfast":
            carbs = [
                x for x in carbs
                if x[0] in [
                    "Oats", "Idli", "Plain Dosa",
                    "Vegetable Poha", "Upma",
                    "Whole Wheat Toast", "Chapati"
                ]
            ]

        if category == "snack":
            carbs = [None] + [
                x for x in carbs
                if x[0] in ["Oats", "Whole Wheat Toast"]
            ]

        budget = analysis.get("budget", {}).get("weekly_budget", "")
        prep = analysis.get("cooking_skills", {}).get(
            "prep_time_daily", ""
        )

        max_prep = {
            "Less than 15 minutes": 15,
            "15-30 minutes": 30,
            "30-60 minutes": 60,
            "1-2 hours": 120,
            "2+ hours": 180
        }.get(prep, 60)

        scored = []

        for protein in proteins:
            for carb in carbs:
                for side in sides:
                    parts = [x for x in [protein, carb, side] if x]

                    base_cal = sum(x[2] for x in parts)
                    base_pro = sum(x[3] for x in parts)
                    base_carb = sum(x[4] for x in parts)
                    base_fat = sum(x[5] for x in parts)

                    ingredients = sorted({
                        ingredient
                        for part in parts
                        for ingredient in part[1]
                    })

                    text = " ".join(ingredients).lower()

                    ratio = round(
                        max(0.5, min(2.5,
                            target_calories / max(base_cal, 1)
                        )), 2
                    )

                    calories = round(base_cal * ratio)
                    protein_g = round(base_pro * ratio)

                    calorie_fit = max(
                        0, 1 - abs(calories - target_calories)
                        / max(target_calories, 1)
                    )

                    protein_fit = max(
                        0, 1 - abs(protein_g - target_protein)
                        / max(target_protein, 1)
                    )

                    favorite_fit = min(
                        1, sum(matches(text, x) for x in favorites) / 3
                    )

                    prep_time = sum(x[6] for x in parts)
                    cost = max(x[8] for x in parts)

                    score = (
                        0.40 * calorie_fit +
                        0.35 * protein_fit +
                        0.25 * favorite_fit
                    )

                    if prep_time > max_prep:
                        score -= 0.15

                    if "Under $50" in budget and cost > 1:
                        score -= 0.15

                    if preference == "Non-Vegetarian":
                        if category in ("lunch", "dinner"):
                            if protein[7] == "meat":
                                score += 0.35
                        elif protein[7] == "egg":
                            score += 0.10

                    if preference == "Eggetarian" and protein[7] == "egg":
                        score += 0.15

                    name = " + ".join(x[0] for x in parts)

                    scored.append({
                        "name": name + f" ({ratio:.2f}x serving)",
                        "base_name": name,
                        "protein_source": protein[0],
                        "dietary_category": protein[7],
                        "calories": calories,
                        "protein": protein_g,
                        "carbs": round(base_carb * ratio),
                        "fat": round(base_fat * ratio),
                        "prep_time": prep_time,
                        "ingredients": ingredients,
                        "portion_multiplier": ratio,
                        "fit_score": max(0, min(1, score)),
                        "_ranking_score": score
                    })

        scored.sort(
            key=lambda x: x["_ranking_score"],
            reverse=True
        )

        # Prioritize meat-based main meals when requested.
        if preference == "Non-Vegetarian" and category in ("lunch", "dinner"):
            meat = [x for x in scored if x["dietary_category"] == "meat"]
            if meat:
                scored = meat

        # Retain a diverse pool instead of three fixed meals.
        diverse = []
        counts = {}

        for item in scored:
            source = item["protein_source"]

            if counts.get(source, 0) >= 12:
                continue

            diverse.append(item)
            counts[source] = counts.get(source, 0) + 1

            if len(diverse) >= 120:
                break

        return diverse


class PersonalizedDietGenerator:
    """Generate highly personalized diet plans based on 6-question assessment"""
    
    def __init__(self, responses: Dict):
        self.responses = responses
        self.ml_engine = MLNutritionEngine()
        
    def generate_diet_plan(self) -> Dict:
        """Generate comprehensive personalized diet plan"""
        
        # Analyze responses
        analysis = self._analyze_responses()
        
        # Generate plan components
        diet_plan = {
            "plan_overview": self._create_plan_overview(analysis),
            "daily_nutrition_targets": self._calculate_nutrition_targets(analysis),
            "meal_structure": self._design_meal_structure(analysis),
            "weekly_meal_plan": self._create_weekly_meals(analysis),
            "food_guidelines": self._create_food_guidelines(analysis),
            "hydration_plan": self._create_hydration_plan(analysis),
            "supplement_recommendations": self._recommend_supplements(analysis),
            "success_tracking": self._create_success_metrics(analysis),
            "lifestyle_integration": self._create_lifestyle_tips(analysis)
        }
        
        return diet_plan
    
    def _analyze_responses(self) -> Dict:

        # COMBINED_SHORT_DIET_V1
        from copy import deepcopy

        self.responses = deepcopy(self.responses)

        meal = self.responses.get("meal_structure", {})
        food = self.responses.get("food_preferences", {})

        preference = food.get(
            "dietary_preference", "Vegetarian"
        )

        meat = {
            "Chicken", "Fish", "Mutton", "Turkey",
            "Lean beef", "Beef", "Pork"
        }

        dairy = {
            "Paneer", "Greek yogurt", "Curd",
            "Milk", "Cheese", "Dairy"
        }

        excluded = set()

        if preference != "Non-Vegetarian":
            excluded.update(meat)

        if preference in ("Vegetarian", "Vegan"):
            excluded.add("Eggs")

        if preference == "Vegan":
            excluded.update(dairy)

        food["favorite_proteins"] = [
            x for x in food.get("favorite_proteins", [])
            if x not in excluded
        ]

        self.responses["food_preferences"] = food

        budget_map = {
            "Low": "Under $50",
            "Medium": "$50-100",
            "High": "$150-200",
            "No preference": ""
        }

        self.responses.setdefault(
            "financial_framework", {}
        )["weekly_budget"] = budget_map.get(
            meal.get("weekly_budget", "No preference"), ""
        )

        prep = meal.get("prep_time_daily", "No preference")

        self.responses.setdefault(
            "cooking_reality", {}
        )["prep_time_daily"] = (
            "2+ hours" if prep == "No preference" else prep
        )

        self.responses.setdefault("hydration_status", {})
        self.responses.setdefault("social_cultural_context", {})
        self.responses.setdefault("hunger_energy_patterns", {})
        self.responses.setdefault("success_definition", [])

        """Analyze user responses to determine plan parameters"""
        
        # Extract key information
        baseline = self.responses.get("quantitative_baseline", {})
        primary_goal = self.responses.get("primary_outcome", "")
        medical = self.responses.get("medical_conditions", [])
        activity = self.responses.get("activity_performance", {})
        
        # Calculate BMR using Mifflin-St Jeor equation
        weight = baseline.get("weight_kg", 70)
        height = baseline.get("height_cm", 170) 
        age = baseline.get("age", 30)
        sex = baseline.get("biological_sex", "Male")
        
        if sex == "Male":
            bmr = 10 * weight + 6.25 * height - 5 * age + 5
        else:
            bmr = 10 * weight + 6.25 * height - 5 * age - 161
        
        # Activity multiplier
        workout_freq = activity.get("workout_frequency", "No regular exercise")
        daily_activity = activity.get("daily_activity", "Desk job, mostly sedentary")
        
        if "No regular exercise" in workout_freq:
            activity_multiplier = {
                "Desk job, mostly sedentary": 1.2,
                "Some walking/standing": 1.375,
                "Moderately active job": 1.55,
                "Very active job": 1.725
            }.get(daily_activity, 1.2)
        elif "1-2 times" in workout_freq:
            activity_multiplier = 1.375
        elif "3-4 times" in workout_freq:
            activity_multiplier = 1.55
        elif "5-6 times" in workout_freq:
            activity_multiplier = 1.725
        else:
            activity_multiplier = 1.9
        
        tdee = bmr * activity_multiplier
        
        # Adjust for goals
        if "stable energy" in primary_goal.lower():
            calorie_target = int(tdee)
            focus = "energy_stability"
        elif "lose body fat" in primary_goal.lower():
            calorie_target = int(tdee - 300) if age >= 18 else int(tdee)
            focus = "fat_loss"
        elif "muscle" in primary_goal.lower():
            calorie_target = int(tdee + 300)
            focus = "muscle_building"
        elif "performance" in primary_goal.lower():
            calorie_target = int(tdee + 200)
            focus = "performance"
        elif "blood sugar" in primary_goal.lower():
            calorie_target = int(tdee)
            focus = "blood_sugar"
        else:
            calorie_target = int(tdee)
            focus = "general_health"
        
        return {
            "bmr": bmr,
            "tdee": tdee,
            "calorie_target": calorie_target,
            "focus": focus,
            "medical_conditions": medical,
            "primary_goal": primary_goal,
            "baseline_data": baseline,
            "activity_level": activity,
            "cooking_skills": self.responses.get("cooking_reality", {}),
            "food_preferences": self.responses.get("food_preferences", {}),
            "meal_structure_pref": self.responses.get("meal_structure", {}),
            "social_context": self.responses.get("social_cultural_context", {}),
            "budget": self.responses.get("financial_framework", {}),
            "relationship_with_food": self.responses.get("food_relationship", ""),
            "success_metrics": self.responses.get("success_definition", [])
        }
    
    def _create_plan_overview(self, analysis: Dict) -> Dict:
        """Create personalized plan overview"""
        
        focus_descriptions = {
            "energy_stability": "Energy Optimization & Metabolic Balance",
            "muscle_building": "Muscle Building & Performance Nutrition", 
            "performance": "Athletic Performance & Recovery",
            "blood_sugar": "Blood Sugar Management & Metabolic Health",
            "fat_loss": "Fat Loss & Muscle Maintenance",
            "general_health": "Comprehensive Health & Wellness"
        }
        
        plan_name = f"Personalized {focus_descriptions[analysis['focus']]} Plan"
        
        description = f"""
        Your custom nutrition plan designed specifically for your goal: "{analysis['primary_goal']}"
        
        This plan is built around your lifestyle, preferences, and metabolic needs with {analysis['calorie_target']} daily calories.
        Every recommendation is tailored to your cooking skills, time availability, and food preferences.
        """
        
        return {
            "plan_name": plan_name,
            "description": description.strip(),
            "primary_focus": analysis["focus"],
            "duration": "12 weeks with ongoing adjustments",
            "created_date": datetime.now().isoformat()
        }
    
    def _calculate_nutrition_targets(self, analysis: Dict) -> Dict:
        """Calculate personalized macro and micronutrient targets"""
        
        calories = analysis["calorie_target"]
        focus = analysis["focus"]
        
        # Protein targets based on goals and activity
        if focus == "fat_loss":
            protein_per_kg = 1.8
        elif focus == "muscle_building":
            protein_per_kg = 2.2
        elif focus == "performance":
            protein_per_kg = 2.0
        else:
            protein_per_kg = 1.6
        
        protein_g = analysis["baseline_data"].get("weight_kg", 70) * protein_per_kg
        protein_calories = protein_g * 4
        
        # Fat targets
        if focus == "blood_sugar":
            fat_percentage = 0.35  # Higher fat for blood sugar control
        else:
            fat_percentage = 0.25
        
        fat_calories = calories * fat_percentage
        fat_g = fat_calories / 9
        
        # Carbs fill the rest
        carb_calories = calories - protein_calories - fat_calories
        carb_g = carb_calories / 4
        
        return {
            "daily_calories": calories,
            "protein_g": round(protein_g, 1),
            "carbs_g": round(carb_g, 1),
            "fat_g": round(fat_g, 1),
            "fiber_g": round(calories / 100, 1),  # 1g per 100 calories
            "water_liters": round(analysis["baseline_data"].get("weight_kg", 70) * 0.035, 1)
        }
    
    def _design_meal_structure(self, analysis: Dict) -> Dict:
        """Design optimal meal timing and structure"""
        
        meal_pref = analysis["meal_structure_pref"].get("meal_preference", "3 larger meals")
        breakfast_timing = analysis["meal_structure_pref"].get("breakfast_timing", "Mid-morning (8-9am)")
        
        if "3 larger meals" in meal_pref:
            structure = {
                "meal_count": 3,
                "breakfast": {"time": breakfast_timing, "calories_percent": 25},
                "lunch": {"time": "12-1pm", "calories_percent": 35},
                "dinner": {"time": "6-7pm", "calories_percent": 40}
            }
        elif "5-6 smaller meals" in meal_pref:
            structure = {
                "meal_count": 5,
                "breakfast": {"time": breakfast_timing, "calories_percent": 20},
                "snack1": {"time": "10-11am", "calories_percent": 10},
                "lunch": {"time": "12-1pm", "calories_percent": 25},
                "snack2": {"time": "3-4pm", "calories_percent": 15},
                "dinner": {"time": "6-7pm", "calories_percent": 30}
            }
        else:
            structure = {
                "meal_count": 4,
                "breakfast": {"time": breakfast_timing, "calories_percent": 20},
                "lunch": {"time": "12-1pm", "calories_percent": 30},
                "snack": {"time": "3-4pm", "calories_percent": 15},
                "dinner": {"time": "6-7pm", "calories_percent": 35}
            }
        
        return structure
    


    def _create_weekly_meals(self, analysis: Dict) -> Dict:
        targets = self._calculate_nutrition_targets(analysis)
        structure = self._design_meal_structure(analysis)

        weekly_recommendations = {}
        ingredients = set()
        used = set()
        source_counts = {}
        pools = {}

        days = [
            "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday"
        ]

        # Generate each meal pool once.
        for meal_type, details in structure.items():
            if not isinstance(details, dict):
                continue

            fraction = details["calories_percent"] / 100
            calories = int(targets["daily_calories"] * fraction)
            protein = round(targets["protein_g"] * fraction, 1)

            pools[meal_type] = (
                calories,
                protein,
                self.ml_engine.generate_meal_recommendations(
                    calories, meal_type, analysis, protein
                )
            )

        for day in days:
            daily_meals = {}

            for meal_type, (calories, protein, pool) in pools.items():

                available = [
                    x for x in pool
                    if x["base_name"] not in used
                ] or pool

                ranked = sorted(
                    available,
                    key=lambda x: (
                        x["_ranking_score"]
                        - 0.10 * source_counts.get(
                            x["protein_source"], 0
                        )
                        + random.uniform(0, 0.08)
                    ),
                    reverse=True
                )

                recommendations = ranked[:3]
                selected = recommendations[0] if recommendations else None

                if selected:
                    used.add(selected["base_name"])

                    source = selected["protein_source"]
                    source_counts[source] = source_counts.get(source, 0) + 1

                    ingredients.update(selected["ingredients"])

                daily_meals[meal_type] = {
                    "nutritional_target": {
                        "calories": calories,
                        "protein": protein
                    },
                    "recommendations": recommendations,
                    "selected_recipe": selected
                }

            weekly_recommendations[day] = daily_meals

        return {
            "ml_powered_recommendations": weekly_recommendations,
            "smart_shopping_list": sorted(ingredients),
            "meal_prep_tips": [
                "Prepare ingredients for the upcoming week",
                "Rotate protein sources and vegetables",
                "Use portion multipliers as approximate guidance",
                "Nutrition values and preparation times are estimates",
                "Verify ingredients and dietary restrictions",
                "Medical restrictions may require professional review"
            ]
        }

    def _create_food_guidelines(self, analysis: Dict) -> Dict:
        """Create personalized food guidelines"""
        
        medical = analysis["medical_conditions"]
        focus = analysis["focus"]
        
        guidelines = {
            "prioritize": [],
            "limit": [],
            "timing": [],
            "special_considerations": []
        }
        
        # Focus-specific guidelines
        if focus == "energy_stability":
            guidelines["prioritize"].extend([
                "Complex carbohydrates for sustained energy",
                "Protein at every meal to stabilize blood sugar",
                "Healthy fats for satiety"
            ])
            guidelines["timing"].append("Eat every 3-4 hours to maintain stable energy")
        
        elif focus == "muscle_building":
            guidelines["prioritize"].extend([
                "High-quality protein sources",
                "Post-workout protein within 2 hours",
                "Adequate carbohydrates for training fuel"
            ])
        

        # General food limits
        guidelines["limit"].extend([
            "Sugary drinks and excessive added sugar",
            "Deep-fried foods",
            "Highly processed snacks",
            "Excessive alcohol consumption"
        ])

        # Goal-specific food limits
        if focus == "muscle_building":
            guidelines["limit"].extend([
                "Low-nutrient, high-calorie junk foods",
                "Excessive calorie surplus"
            ])

        elif focus == "energy_stability":
            guidelines["limit"].extend([
                "Excessive caffeine",
                "Large portions of refined carbohydrates"
            ])

        elif focus in ("weight_loss", "fat_loss"):
            guidelines["limit"].extend([
                "Excessive portion sizes",
                "High-calorie sauces and dressings"
            ])

        # Medical condition modifications
        if "Diabetes" in medical:
            guidelines["special_considerations"].append("Focus on low glycemic index foods")
            guidelines["limit"].append("Simple sugars and refined carbohydrates")
        
        if "IBS" in medical:
            guidelines["special_considerations"].append("Consider low-FODMAP approach")
            guidelines["limit"].append("High-fiber foods initially")
        
        return guidelines
    
    def _create_hydration_plan(self, analysis: Dict) -> Dict:
        """Create personalized hydration strategy"""
        
        current_water = self.responses.get("hydration_status", {}).get("water_glasses", 4)
        target_water = analysis["baseline_data"].get("weight_kg", 70) * 0.035
        
        return {
            "daily_water_target": f"{target_water:.1f} liters",
            "current_intake": f"{current_water} glasses",
            "improvement_needed": target_water > (current_water * 0.25),
            "hydration_tips": [
                "Start each day with a glass of water",
                "Drink water before, during, and after workouts",
                "Set hourly reminders if needed"
            ]
        }
    
    def _recommend_supplements(self, analysis: Dict) -> Dict:
        """Recommend supplements based on individual needs"""
        
        recommendations = {
            "essential": [],
            "beneficial": [],
            "considerations": []
        }
        
        # Basic recommendations
        recommendations["essential"].append("High-quality multivitamin")
        
        if analysis["focus"] == "muscle_building":
            recommendations["beneficial"].extend([
                "Whey protein powder (if needed to meet protein targets)",
                "Creatine monohydrate (3-5g daily)"
            ])
        
        if "Vitamin D deficiency" in analysis["medical_conditions"]:
            recommendations["essential"].append("Vitamin D3 supplement")
        
        recommendations["considerations"].append("Consult healthcare provider before starting any supplements")
        
        return recommendations
    
    def _create_success_metrics(self, analysis: Dict) -> Dict:
        """Define personalized success metrics"""
        
        user_metrics = analysis["success_metrics"]
        
        return {
            "primary_metrics": user_metrics[:3] if len(user_metrics) >= 3 else user_metrics,
            "tracking_methods": [
                "Daily energy level rating (1-10)",
                "Weekly progress photos",
                "Monthly body measurements",
                "Sleep quality tracking"
            ],
            "check_in_frequency": "Weekly self-assessment, monthly plan review"
        }
    
    def _create_lifestyle_tips(self, analysis: Dict) -> Dict:
        """Create lifestyle integration strategies"""
        
        social_context = analysis["social_context"]
        budget = analysis["budget"]
        
        tips = {
            "meal_prep": [],
            "social_eating": [],
            "budget_friendly": [],
            "time_saving": []
        }
        
        # Cooking skill-based tips
        cooking_skill = analysis["cooking_skills"].get("cooking_skill", 5)
        if cooking_skill <= 3:
            tips["time_saving"].extend([
                "Use pre-cut vegetables to save time",
                "Batch cook proteins on weekends",
                "Keep healthy frozen meals as backup"
            ])
        
        # Budget considerations
        weekly_budget = budget.get("weekly_budget", "$100-150")
        if "Under $50" in weekly_budget:
            tips["budget_friendly"].extend([
                "Buy proteins in bulk and freeze portions",
                "Use dried beans and lentils as protein sources",
                "Shop seasonal produce for best prices"
            ])
        

        defaults = {
            "meal_prep": [
                "Plan your meals for the upcoming week",
                "Prepare ingredients in advance",
                "Store prepared meals safely"
            ],
            "social_eating": [
                "Choose balanced meals when eating outside",
                "Eat mindfully during social gatherings"
            ],
            "budget_friendly": [
                "Buy seasonal fruits and vegetables",
                "Include affordable protein sources such as lentils",
                "Prepare meals at home when possible"
            ],
            "time_saving": [
                "Prepare overnight oats for breakfast",
                "Batch cook grains and vegetables",
                "Keep convenient nutritious snacks available"
            ]
        }

        for category, suggestions in defaults.items():
            if not tips.get(category):
                tips[category] = suggestions

        return tips
    
    def _get_meal_prep_tips(self, skill_level: int, prep_time: str) -> List[str]:
        """Get meal prep tips based on skill and time"""
        
        tips = []
        
        if skill_level <= 3:
            tips.extend([
                "Start with simple assembly meals",
                "Use pre-cooked proteins like rotisserie chicken",
                "Invest in good food storage containers"
            ])
        
        if "Less than 15 minutes" in prep_time:
            tips.extend([
                "Prepare overnight oats for quick breakfasts",
                "Use slow cooker or instant pot for hands-off cooking",
                "Keep healthy snacks pre-portioned"
            ])
        
        return tips

def main():
    """Main diet planner interface with 6-question assessment"""
    
    # Add custom CSS for better readability
    from ui_utils import apply_legendary_styles
    apply_legendary_styles()
    
    st.title("🥗 Advanced Diet Planner")
    st.markdown("*World-class personalized nutrition plans based on 6 essential questions*")
    
    # Initialize recommendation engine
    engine = DietRecommendationEngine()
    
    # Initialize session state

    # QUICK_DEMO_MODE
    if st.button("⚡ Quick Demo - Generate Diet Plan", key="quick_diet_demo"):
        demo_responses = {'primary_outcome': 'I need to fuel my workouts to build muscle',
         'quantitative_baseline': {'age': 22,
                                   'height_cm': 175,
                                   'weight_kg': 75,
                                   'biological_sex': 'Male'},
         'activity_performance': {'workout_frequency': '3-4 times per week',
                                  'daily_activity': 'Some walking/standing'},
         'food_preferences': {'dietary_preference': 'Non-Vegetarian',
                              'favorite_proteins': [],
                              'favorite_carbs': [],
                              'favorite_vegetables': [],
                              'disliked_foods': []},
         'medical_conditions': ['None'],
         'meal_structure': {'meal_preference': '3 larger meals',
                            'breakfast_timing': 'Mid-morning (8-9am)',
                            'weekly_budget': 'No preference',
                            'prep_time_daily': 'No preference'}}

        st.session_state["quick_diet_responses"] = demo_responses

        with st.spinner("Generating demo diet plan..."):
            st.session_state["quick_diet_plan"] = PersonalizedDietGenerator(
                demo_responses
            ).generate_diet_plan()
        st.rerun()

    if st.session_state.get("quick_diet_plan") is not None:
        st.success("Demo Diet Plan - Fictional sample profile")

        if st.button("Exit Demo Mode", key="exit_diet_demo"):
            st.session_state.pop("quick_diet_plan", None)
            st.session_state.pop("quick_diet_responses", None)
            st.rerun()

        from planner_profile_editor import edit_planner_profile

        responses = st.session_state.get("quick_diet_responses")

        if responses is not None:
            updated = edit_planner_profile(
                engine.questions,
                responses,
                "demo_diet_profile"
            )

            if updated is not None:
                try:
                    with st.spinner("Updating your plan..."):
                        new_plan = PersonalizedDietGenerator(
                            updated
                        ).generate_diet_plan()

                    st.session_state["quick_diet_responses"] = updated
                    st.session_state["quick_diet_plan"] = new_plan
                    st.success("Profile and plan updated successfully!")

                except Exception:
                    st.error("Unable to update plan. Check your answers.")
        else:
            st.info("Click Quick Demo again to load the editable profile.")

        display_diet_plan(st.session_state["quick_diet_plan"])
        return

    if "diet_questionnaire_step" not in st.session_state:
        st.session_state.diet_questionnaire_step = 0
    if "diet_responses" not in st.session_state:
        st.session_state.diet_responses = {}
    if "diet_plan" not in st.session_state:
        st.session_state.diet_plan = None
    
    # Show introduction
    if st.session_state.diet_questionnaire_step == 0:
        st.markdown("""
        ### 🎯 The Science of Personalized Nutrition
        
        As a world-renowned dietitian, I believe a nutrition plan is not a set of rules to follow, 
        but a **personalized blueprint** for nourishing your unique body and life.
        
        **Why 6 Questions?**
        - Generic plans are destined to fail
        - Your body, lifestyle, and goals are unique
        - Every recommendation will be tailored specifically to YOU
        
        **What You'll Get:**
        - Scientifically calculated calorie and macro targets
        - Meal plans based on your preferences and cooking skills
        - Strategies that fit your lifestyle and budget
        - Success metrics that matter to YOU
        """)
        
        if st.button("🚀 Start Your Personalized Assessment", type="primary"):
            st.session_state.diet_questionnaire_step = 1
            st.rerun()
        
        return
    
    questions = engine.questions
    total_questions = len(questions)
    
    # Progress tracking
    if st.session_state.diet_questionnaire_step <= total_questions:
        progress = (st.session_state.diet_questionnaire_step - 1) / total_questions
        st.progress(progress)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.caption(f"Question {st.session_state.diet_questionnaire_step} of {total_questions}")
        with col2:
            st.caption(f"Progress: {int(progress * 100)}%")
        with col3:
            current_section = questions[st.session_state.diet_questionnaire_step - 1]["section"]
            st.caption(f"📋 {current_section}")
    
    # Show current question
    if st.session_state.diet_questionnaire_step <= total_questions:
        current_q = questions[st.session_state.diet_questionnaire_step - 1]
        
        st.subheader(f"Question {st.session_state.diet_questionnaire_step}")
        st.markdown(f"**{current_q['question']}**")
        
        # Show why this question matters
        with st.expander("💡 Why this question matters"):
            st.info(current_q['why'])
        
        # Handle different question types
        response = None
        
        if current_q['type'] == 'selectbox':
            response = st.selectbox("Select your answer:", current_q['options'])
        
        elif current_q['type'] == 'multiselect':
            response = st.multiselect("Select all that apply:", current_q['options'])
        
        elif current_q['type'] == 'text_area':
            response = st.text_area(
                "Your answer:", 
                placeholder=current_q.get('placeholder', ''),
                height=100
            )
        
        elif current_q['type'] == 'form':
            st.markdown("**Please provide the following information:**")
            response = {}
            
            for field_name, field_config in current_q['fields'].items():
                if field_config['type'] == 'number':
                    response[field_name] = st.number_input(
                        field_config.get('label', field_name.replace('_', ' ').title()),
                        min_value=field_config.get('min', 0),
                        max_value=field_config.get('max', 1000),
                        value=field_config.get('min', 0)
                    )
                elif field_config['type'] == 'selectbox':
                    response[field_name] = st.selectbox(
                        field_config.get('label', field_name.replace('_', ' ').title()),
                        field_config['options']
                    )
                elif field_config['type'] == 'multiselect':
                    response[field_name] = st.multiselect(
                        field_config.get('label', field_name.replace('_', ' ').title()),
                        field_config['options']
                    )
                elif field_config['type'] == 'slider':
                    response[field_name] = st.slider(
                        field_config.get('label', field_name.replace('_', ' ').title()),
                        field_config['min'],
                        field_config['max'],
                        value=field_config.get('min', 0)
                    )
        
        # Navigation buttons
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.session_state.diet_questionnaire_step > 1:
                if st.button("← Previous", key="prev_diet"):
                    st.session_state.diet_questionnaire_step -= 1
                    st.rerun()
        
        with col2:
            if st.button("Skip Question", key="skip_diet"):
                st.session_state.diet_questionnaire_step += 1
                st.rerun()
        
        with col3:
            if st.button("Next →", type="primary", key="next_diet"):
                # Save response
                st.session_state.diet_responses[current_q['id']] = response
                st.session_state.diet_questionnaire_step += 1
                st.rerun()
    
    else:
        # Generate and display diet plan
        if st.session_state.diet_plan is None:
            with st.spinner("🧠 Creating your personalized nutrition plan..."):
                status_placeholder = st.empty()
                status_placeholder.info("🔬 Analyzing your metabolic profile...")
                time.sleep(1)
                
                status_placeholder.info("🍽️ Designing your meal structure...")
                generator = PersonalizedDietGenerator(st.session_state.diet_responses)
                time.sleep(1)
                
                status_placeholder.info("📊 Calculating your nutrition targets...")
                st.session_state.diet_plan = generator.generate_diet_plan()
                
                # Track plan creation
                try:
                    from mixpanel_analytics import analytics
                    user_id = st.session_state.user['user_id'] if 'user' in st.session_state else "guest"
                    plan = st.session_state.diet_plan
                    targets = plan['daily_nutrition_targets']
                    overview = plan['plan_overview']
                    
                    analytics.track_nutrition_plan_created(
                        user_id,
                        overview['primary_focus'],
                        targets['daily_calories'],
                        overview['plan_name']
                    )
                    
                    # Also set user nutrition preferences
                    analytics.set_nutrition_preferences(
                        user_id,
                        targets['daily_calories'],
                        overview['primary_focus'],
                        0 # Meals logged week placeholder
                    )
                except Exception as e:
                    print(f"Analytics error: {e}")

                time.sleep(1)
                
                status_placeholder.success("✅ Your personalized nutrition plan is ready!")
                time.sleep(1)
                status_placeholder.empty()
        
        # Display the plan

        from planner_profile_editor import edit_planner_profile

        updated = edit_planner_profile(
            engine.questions,
            st.session_state.diet_responses,
            "diet_profile"
        )

        if updated is not None:
            try:
                new_plan = PersonalizedDietGenerator(
                    updated
                ).generate_diet_plan()

                st.session_state.diet_responses = updated
                st.session_state.diet_plan = new_plan
                st.success("Diet plan updated successfully!")
            except Exception:
                st.error("Unable to update plan. Check your answers.")

        display_diet_plan(st.session_state.diet_plan)
        
        # Save plan
        if st.button("💾 Save Plan", key="save_diet_plan"):
            st.success("Plan saved!")
        
        # Reset button
        if st.button("🔄 Start Over", key="reset_diet"):
            st.session_state.diet_questionnaire_step = 0
            st.session_state.diet_responses = {}
            st.session_state.diet_plan = None
            st.rerun()


def generate_diet_pdf(plan: Dict) -> bytes:
    from io import BytesIO
    from xml.sax.saxutils import escape
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    )

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "DietTitle",
        parent=styles["Heading1"],
        fontSize=24,
        leading=29,
        textColor=colors.darkblue,
        alignment=1,
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        "DietHeading",
        parent=styles["Heading2"],
        fontSize=16,
        leading=20,
        textColor=colors.darkgreen,
        spaceBefore=14,
        spaceAfter=10
    )

    story = []

    def heading(text):
        story.append(Paragraph(escape(str(text)), heading_style))

    def paragraph(text):
        story.append(Paragraph(escape(str(text)), styles["Normal"]))
        story.append(Spacer(1, 5))

    def bullet(text):
        paragraph("• " + str(text))

    def table(rows, widths):
        data = [
            [Paragraph(escape(str(cell)), styles["Normal"])
             for cell in row]
            for row in rows
        ]

        t = Table(data, colWidths=widths, repeatRows=1)

        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.whitesmoke, colors.white]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
        ]))

        story.append(t)
        story.append(Spacer(1, 12))

    overview = plan["plan_overview"]
    targets = plan["daily_nutrition_targets"]

    story.append(Paragraph("FOREVER FIT", title_style))
    story.append(Paragraph("Personalized Diet Plan", title_style))

    paragraph("Generated: " + datetime.now().strftime("%d %B %Y"))

    heading("1. Plan Overview")
    paragraph(overview["plan_name"])
    paragraph(overview["description"])

    heading("2. Daily Nutrition Targets")

    table([
        ["Nutrient", "Daily Target"],
        ["Calories", f"{targets['daily_calories']} kcal"],
        ["Protein", f"{targets['protein_g']} g"],
        ["Carbohydrates", f"{targets['carbs_g']} g"],
        ["Fat", f"{targets['fat_g']} g"],
        ["Fiber", f"{targets['fiber_g']} g"],
        ["Water", f"{targets['water_liters']} L"]
    ], [240, 240])

    heading("3. Meal Structure")

    structure = plan["meal_structure"]
    paragraph(f"Recommended meals: {structure['meal_count']} per day")

    rows = [["Meal", "Time", "Calorie Allocation"]]

    for meal, details in structure.items():
        if isinstance(details, dict) and "time" in details:
            rows.append([
                meal.replace("_", " ").title(),
                details["time"],
                f"{details['calories_percent']}%"
            ])

    table(rows, [140, 200, 140])

    heading("4. Personalized Food Guidelines")

    for category, items in plan["food_guidelines"].items():
        if items:
            paragraph(category.replace("_", " ").title())
            for item in items:
                bullet(item)

    heading("5. Seven-Day Meal Recommendations")

    weekly = plan["weekly_meal_plan"]

    for day, meals in weekly.get(
        "ml_powered_recommendations", {}
    ).items():

        heading(day)

        rows = [["Meal", "Recommended Food", "Calories", "Protein"]]

        for meal_type, meal_data in meals.items():
            recipe = meal_data.get("selected_recipe")

            if recipe:
                rows.append([
                    meal_type.replace("_", " ").title(),
                    recipe["name"],
                    f"{recipe['calories']} kcal",
                    f"{recipe['protein']} g"
                ])

        if len(rows) > 1:
            table(rows, [80, 220, 90, 90])
        else:
            paragraph("No matching recipes available.")

    heading("6. Smart Shopping List")

    shopping = weekly.get("smart_shopping_list", [])

    if shopping:
        for item in shopping:
            bullet(item)
    else:
        paragraph("No shopping items generated.")

    heading("7. Meal Preparation Tips")

    for tip in weekly.get("meal_prep_tips", []):
        bullet(tip)

    heading("8. Lifestyle Integration Tips")

    for category, tips in plan.get(
        "lifestyle_integration", {}
    ).items():
        if tips:
            paragraph(category.replace("_", " ").title())
            for tip in tips:
                bullet(tip)

    heading("9. Success Tracking")

    for category, items in plan.get(
        "success_tracking", {}
    ).items():
        paragraph(category.replace("_", " ").title())

        if isinstance(items, list):
            for item in items:
                bullet(item)
        else:
            paragraph(items)

    heading("Important Note")
    paragraph(
        "Meal recommendations are estimates. Adjust portions "
        "to meet your nutritional targets and check ingredients "
        "for allergies and dietary restrictions."
    )

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(colors.grey)
        canvas.drawString(45, 25, "Forever Fit | AI Fitness Coach")
        canvas.drawRightString(
            A4[0] - 45, 25, f"Page {doc.page}"
        )
        canvas.restoreState()

    doc.build(
        story,
        onFirstPage=footer,
        onLaterPages=footer
    )

    return buffer.getvalue()


def display_diet_plan(plan: Dict):
    """Display the generated personalized diet plan"""
    
    st.success("🎉 Your Personalized Nutrition Plan is Ready!")
    
    # Plan Overview
    overview = plan['plan_overview']
    st.header(overview['plan_name'])
    st.markdown(overview['description'])
    
    # Daily Nutrition Targets
    st.subheader("🎯 Your Daily Nutrition Targets")
    targets = plan['daily_nutrition_targets']
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Calories", f"{targets['daily_calories']}")
    with col2:
        st.metric("Protein", f"{targets['protein_g']}g")
    with col3:
        st.metric("Carbs", f"{targets['carbs_g']}g")
    with col4:
        st.metric("Fat", f"{targets['fat_g']}g")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Fiber", f"{targets['fiber_g']}g")
    with col2:
        st.metric("Water", f"{targets['water_liters']}L")
    
    # Meal Structure
    st.subheader("⏰ Your Optimal Meal Structure")
    structure = plan['meal_structure']
    st.write(f"**Recommended:** {structure['meal_count']} meals per day")
    
    for meal, details in structure.items():
        if isinstance(details, dict) and 'time' in details:
            st.write(f"• **{meal.title()}**: {details['time']} ({details['calories_percent']}% of daily calories)")
    
    # Food Guidelines
    st.subheader("📋 Your Personalized Food Guidelines")
    guidelines = plan['food_guidelines']
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**✅ Prioritize:**")
        for item in guidelines['prioritize']:
            st.write(f"• {item}")
    
    with col2:
        st.markdown("**⚠️ Limit:**")
        for item in guidelines['limit']:
            st.write(f"• {item}")
    
    if guidelines['special_considerations']:
        st.markdown("**🏥 Special Considerations:**")
        for item in guidelines['special_considerations']:
            st.write(f"• {item}")
    
    # ML-Powered Meal Recommendations
    st.subheader("🤖 AI-Powered Meal Recommendations")
    st.caption("Closest available recipes based on calorie targets. Adjust portions and sides to meet your nutritional needs.")
    
    if 'ml_powered_recommendations' in plan['weekly_meal_plan']:
        ml_recommendations = plan['weekly_meal_plan']['ml_powered_recommendations']
        
        # Show today's recommendations
        today = datetime.now().strftime("%A")
        if today in ml_recommendations:
            st.markdown(f"### 📅 Today's Recommendations ({today})")
            
            today_meals = ml_recommendations[today]
            
            for meal_type, meal_data in today_meals.items():
                if meal_data.get('recommendations'):
                    target = meal_data['nutritional_target']
                    st.markdown(f"**{meal_type.title()}** (Target: {target['calories']} cal, {target['protein']}g protein)")
                    
                    for i, recipe in enumerate(meal_data['recommendations'][:3]):
                        with st.expander(f"Option {i+1}: {recipe['name']} ({recipe['fit_score']:.0%} calorie match)"):
                            col1, col2 = st.columns([2, 1])
                            with col1:
                                st.write(f"🔥 {recipe['calories']} cal | 💪 {recipe['protein']}g protein")
                                st.write(f"⏱️ {recipe['prep_time']} min prep")
                                st.markdown("**Ingredients:**")
                                for ingredient in recipe['ingredients']:
                                    st.write(f"• {ingredient}")
                                # FOREVER_FIT_PREPARATION_DISPLAY_V1
                                from meal_preparation import get_meal_preparation
                                st.markdown("**👨‍🍳 How to Prepare**")
                                for guide in get_meal_preparation(recipe):
                                    st.markdown(f"**{guide['dish']}**")
                                    if guide["steps"]:
                                        st.markdown("\n".join(
                                            f"{number}. {instruction}"
                                            for number, instruction in enumerate(guide["steps"], start=1)
                                        ))
                                    else:
                                        st.caption("A preparation guide is not yet available for this dish.")
                                st.caption(
                                    "Use the listed meal ingredients and water as needed. "
                                    "Soaking, fermentation and marination may take additional time."
                                )
                    st.divider()
        
        # Show shopping list
        st.subheader("🛒 Smart Shopping List")
        shopping_list = plan['weekly_meal_plan']['smart_shopping_list']
        
        col1, col2, col3 = st.columns(3)
        for i, item in enumerate(shopping_list):
            with [col1, col2, col3][i % 3]:
                st.write(f"☐ {item}")
    
    # Success Tracking
    st.subheader("📈 How to Track Your Success")
    success = plan['success_tracking']
    
    st.markdown("**Your Personal Success Metrics:**")
    for metric in success['primary_metrics']:
        st.write(f"• {metric}")
    
    st.markdown("**Tracking Methods:**")
    for method in success['tracking_methods']:
        st.write(f"• {method}")
    
    # Lifestyle Tips
    st.subheader("💡 Lifestyle Integration Tips")
    lifestyle = plan['lifestyle_integration']
    
    for category, tips in lifestyle.items():
        if tips:
            st.markdown(f"**{category.replace('_', ' ').title()}:**")
            for tip in tips:
                st.write(f"• {tip}")
    
    # Download options
    st.divider()
    st.subheader("📥 Save Your Plan")

    try:
        pdf_data = generate_diet_pdf(plan)

        st.download_button(
            label="📕 Download Diet Plan as PDF",
            data=pdf_data,
            file_name=f"ForeverFit_Diet_Plan_{datetime.now().strftime('%Y%m%d')}.pdf",
            mime="application/pdf",
            key="download_diet_pdf",
            type="primary"
        )

    except Exception as e:
        st.warning(f"PDF generation unavailable: {e}")


    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📄 Download Complete Plan", type="primary"):
            plan_text = f"""
{overview['plan_name']}
Generated: {datetime.now().strftime('%B %d, %Y')}

DAILY NUTRITION TARGETS:
• Calories: {targets['daily_calories']}
• Protein: {targets['protein_g']}g
• Carbs: {targets['carbs_g']}g
• Fat: {targets['fat_g']}g
• Fiber: {targets['fiber_g']}g
• Water: {targets['water_liters']}L

{overview['description']}

ML-POWERED MEAL RECOMMENDATIONS:
"""
            
            if 'ml_powered_recommendations' in plan['weekly_meal_plan']:
                ml_recs = plan['weekly_meal_plan']['ml_powered_recommendations']
                for day, meals in ml_recs.items():
                    plan_text += f"\n{day.upper()}:\n"
                    for meal_type, meal_data in meals.items():
                        selected = meal_data.get('selected_recipe')
                        if selected:
                            plan_text += f"  {meal_type.title()}: {selected['name']} ({selected['calories']} cal)\n"
            
            import json
            plan_text += "\n\nCOMPLETE PLAN DETAILS:\n"
            plan_text += json.dumps(plan, indent=2, ensure_ascii=False, default=str)
            st.download_button(
                "📄 Get Your Plan",
                plan_text,
                file_name=f"ml_diet_plan_{datetime.now().strftime('%Y%m%d')}.txt",
                mime="text/plain"
            )
    
    with col2:
        if st.button("🛒 Smart Shopping List"):
            shopping_list = plan['weekly_meal_plan'].get('smart_shopping_list', [])
            shopping_text = "SMART SHOPPING LIST\n" + "="*20 + "\n\n"
            for item in shopping_list:
                shopping_text += f"☐ {item}\n"
            
            st.download_button(
                "🛒 Get Shopping List",
                shopping_text,
                file_name=f"shopping_list_{datetime.now().strftime('%Y%m%d')}.txt",
                mime="text/plain"
            )

if __name__ == "__main__":
    main()