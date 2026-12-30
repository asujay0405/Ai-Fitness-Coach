"""Offline preparation guides for the Forever Fit recipe catalogue.

The guides use each dish's existing ingredients plus water where needed.
They intentionally do not invent ingredient quantities or calorie estimates.
Food safety references:
https://www.foodsafety.gov/food-safety-charts/safe-minimum-internal-temperatures
https://www.fda.gov/media/83271/download (Bad Bug Book, kidney beans)
"""
import re

# FOREVER_FIT_MEAL_PREPARATION_V1

PREPARATION = {
    # PROTEIN DISHES
    "Grilled Chicken": (
        "Pat the chicken portions dry with a clean paper towel. Keep raw chicken separate from other food.",
        "Preheat a grill or non-stick grill pan over medium heat.",
        "Grill, turning as needed, until the thickest part reaches 74°C (165°F) on a food thermometer.",
        "Transfer to a clean plate and serve with the other meal components."
    ),
    "Chicken Curry": (
        "Cut the chicken into even pieces using a separate board.",
        "Mix the listed curry spices with a little water in a saucepan.",
        "Add the chicken and enough water to make a light gravy; bring to a simmer.",
        "Cover and cook, stirring occasionally, until the chicken reaches 74°C (165°F). Serve hot."
    ),
    "Chicken Tikka": (
        "Cut the chicken into evenly sized pieces.",
        "Coat with yogurt and the listed spices; cover and marinate in the refrigerator.",
        "Arrange on a baking tray or grill pan, leaving space between the pieces.",
        "Grill or bake until the chicken reaches 74°C (165°F). Use a clean plate for serving."
    ),
    "Fish Curry": (
        "Prepare the fish portions and check for bones.",
        "Mix the curry spices with water and bring the gravy to a gentle simmer.",
        "Add the fish carefully and simmer without excessive stirring.",
        "Cook the fish to 63°C (145°F), then serve with the other components."
    ),
    "Grilled Fish": (
        "Pat the fish dry and check for bones.",
        "Heat a non-stick grill pan over medium heat.",
        "Grill carefully on both sides until the centre reaches 63°C (145°F).",
        "Lift onto a clean plate and serve."
    ),
    "Baked Salmon": (
        "Preheat the oven to 200°C (400°F).",
        "Place the salmon on a lined baking tray, checking for bones.",
        "Bake until the thickest part reaches 63°C (145°F).",
        "Serve warm with the grain and side from the meal."
    ),
    "Mutton Curry": (
        "Cut whole-cut goat or lamb into even pieces on a separate board.",
        "Combine curry spices with water in a saucepan or pressure cooker.",
        "Simmer or pressure-cook according to the appliance instructions until the meat is tender.",
        "Check whole-cut meat reaches at least 63°C (145°F) and rest for 3 minutes before serving; ground mutton must reach 71°C (160°F)."
    ),
    "Turkey Roast": (
        "Preheat the oven to 190°C (375°F).",
        "Place the turkey portion in a roasting dish.",
        "Roast until a food thermometer reads 74°C (165°F) in the thickest part.",
        "Transfer to a clean board and slice to serve."
    ),
    "Egg Bhurji": (
        "Wash and chop the tomatoes.",
        "Crack the eggs into a bowl and whisk.",
        "Soften the tomatoes in a non-stick pan, adding a small splash of water if needed.",
        "Add the eggs and stir until the mixture is fully set and reaches 71°C (160°F)."
    ),
    "Boiled Eggs": (
        "Place the eggs in a saucepan and cover with water.",
        "Bring the water to a boil and cook until both the whites and yolks are firm.",
        "Cool briefly under clean running water and peel.",
        "Serve immediately or keep refrigerated until needed."
    ),
    "Egg Curry": (
        "Boil the eggs until both the whites and yolks are firm, then peel.",
        "Mix curry spices with water in a saucepan and simmer to form a gravy.",
        "Add the boiled eggs and heat through.",
        "Serve the eggs with the gravy and the other listed components."
    ),
    "Vegetable Omelette": (
        "Wash and chop the spinach.",
        "Whisk the eggs and stir in the spinach.",
        "Pour into a preheated non-stick pan over medium-low heat.",
        "Fold or turn the omelette and cook until fully set at 71°C (160°F)."
    ),
    "Paneer Bhurji": (
        "Crumble the paneer and chop the tomatoes.",
        "Soften the tomatoes in a non-stick pan with a small splash of water.",
        "Add the paneer and stir gently until steaming hot.",
        "Serve immediately with the rest of the meal."
    ),
    "Grilled Paneer": (
        "Cut the paneer into thick slices or cubes.",
        "Preheat a non-stick pan or grill.",
        "Cook the paneer on each side until lightly golden and hot throughout.",
        "Serve warm."
    ),
    "Greek Yogurt": (
        "Use fresh pasteurized Greek yogurt kept refrigerated.",
        "Spoon the required serving into a clean bowl.",
        "Serve chilled alongside the other dish components."
    ),
    "Dal Tadka": (
        "Rinse the lentils thoroughly.",
        "Add fresh water and simmer until the lentils are soft and fully cooked.",
        "Stir the listed spices into a small amount of hot water, then add to the dal.",
        "Simmer briefly and serve warm."
    ),
    "Chana Masala": (
        "Use fully cooked chickpeas; drain and rinse if canned.",
        "Mix the listed curry spices with water in a saucepan.",
        "Add the chickpeas and simmer until hot and the gravy thickens.",
        "Serve with the chosen grain or bread."
    ),
    "Rajma Curry": (
        "Use fully cooked kidney beans, preferably canned for a quick meal; drain and rinse.",
        "Do not use raw or merely soaked kidney beans.",
        "Simmer the listed curry spices with water, add the cooked beans and heat until steaming hot.",
        "Serve the curry with the selected grain or bread."
    ),
    "Tofu Stir Fry": (
        "Drain the tofu, then cut it into cubes.",
        "Wash and chop the listed vegetables into even pieces.",
        "Heat a non-stick pan and cook the vegetables, using a splash of water as needed.",
        "Add the tofu and toss gently until everything is hot and the vegetables are tender."
    ),
    "Soya Chunks Curry": (
        "Prepare the soya chunks in water according to the package directions.",
        "Drain, rinse if instructed, and squeeze out excess water.",
        "Mix curry spices with water and simmer into a gravy.",
        "Add the prepared chunks and simmer until tender and hot throughout."
    ),
    "Moong Dal": (
        "Rinse the moong lentils until the water is mostly clear.",
        "Add fresh water and bring to a boil.",
        "Reduce the heat and simmer until the lentils are soft and thoroughly cooked.",
        "Stir to the desired consistency, adding water if needed, and serve warm."
    ),
    "Sprouted Moong": (
        "Use the listed cooked moong sprouts, not raw sprouts.",
        "Steam or heat the sprouts thoroughly until steaming hot throughout.",
        "Drain any excess water and serve warm."
    ),
    "Black Bean Salad": (
        "Use fully cooked black beans; drain and rinse if canned.",
        "Wash and chop the tomatoes.",
        "Combine the beans and tomatoes in a clean bowl.",
        "Serve promptly or keep refrigerated."
    ),
    "Tofu Scramble": (
        "Drain and crumble the tofu.",
        "Wash and chop the spinach.",
        "Heat a non-stick pan and soften the spinach with a splash of water.",
        "Add the crumbled tofu and stir until hot throughout."
    ),

    # GRAINS / CARBOHYDRATE DISHES
    "Steamed Rice": (
        "Rinse the rice with clean water.",
        "Add water according to the rice package instructions.",
        "Cover and cook until the grains are tender and the water is absorbed.",
        "Let the rice stand briefly, then fluff and serve hot."
    ),
    "Brown Rice": (
        "Rinse the brown rice.",
        "Add water using the ratio on its package.",
        "Cover and simmer until the grains are tender.",
        "Rest for a few minutes, fluff and serve warm."
    ),
    "Chapati": (
        "Gradually mix water into the whole wheat flour to form a soft dough.",
        "Knead, rest briefly and divide into portions.",
        "Roll each portion into a thin round.",
        "Cook on a hot tawa on both sides until the dough is cooked through."
    ),
    "Ragi Mudde": (
        "Mix a little ragi flour with cool water to form a lump-free slurry.",
        "Bring fresh water to a boil, add the slurry and gradually stir in the remaining flour.",
        "Cook on low heat, stirring firmly until the mixture thickens and the flour is fully cooked.",
        "Shape into a soft ball using a clean spoon and serve warm."
    ),
    "Quinoa": (
        "Rinse the quinoa thoroughly in a fine sieve.",
        "Add water according to the package directions and bring to a boil.",
        "Cover and simmer until tender and the water is absorbed.",
        "Rest briefly, then fluff with a fork."
    ),
    "Sweet Potato": (
        "Wash the sweet potato and cut into even pieces.",
        "Steam or boil in water until soft and easily pierced with a fork.",
        "Drain and serve warm."
    ),
    "Millet Rice": (
        "Rinse the millets thoroughly.",
        "Add water according to the variety and package directions.",
        "Cover and simmer until the grains are soft and the water is absorbed.",
        "Rest briefly and fluff before serving."
    ),
    "Whole Wheat Toast": (
        "Check that the bread is fresh.",
        "Toast the whole wheat bread in a toaster or on a dry tawa.",
        "Serve warm alongside the selected dishes."
    ),
    "Vegetable Poha": (
        "Quickly rinse the rice flakes and leave them to soften.",
        "Cook the peas in a little water until tender.",
        "Add the softened poha and toss gently in a non-stick pan.",
        "Cover briefly and cook until hot throughout."
    ),
    "Oats": (
        "Add the oats and water to a saucepan.",
        "Simmer according to the package directions, stirring occasionally.",
        "Cook until soft and creamy, then serve warm."
    ),
    "Idli": (
        "Use properly fermented rice-and-lentil idli batter, prepared ahead or purchased ready-made.",
        "Pour the batter into clean non-stick idli moulds.",
        "Steam until set and a skewer inserted into the centre comes out clean.",
        "Allow a brief rest and remove the idlis from the moulds."
    ),
    "Plain Dosa": (
        "Use properly fermented rice-and-lentil dosa batter prepared ahead or purchased ready-made.",
        "Heat a tawa and lightly coat it with the listed oil.",
        "Spread a ladle of batter into a thin round.",
        "Cook until the surface sets and the underside is golden, turning if needed."
    ),
    "Upma": (
        "Dry-roast the semolina in a pan until lightly fragrant, then set aside.",
        "Wash and chop the vegetables; simmer in water until nearly tender.",
        "Gradually stir in the semolina to avoid lumps.",
        "Cook over low heat until the semolina is soft and the water is absorbed."
    ),
    "Whole Wheat Pasta": (
        "Bring a pot of water to a boil.",
        "Cook the whole wheat pasta according to the package directions.",
        "Drain when tender and serve with the other meal components."
    ),

    # SIDES
    "Cucumber Salad": (
        "Rinse the cucumber and tomatoes under running water.",
        "Slice or dice both vegetables.",
        "Combine in a clean bowl and serve fresh."
    ),
    "Sauteed Spinach": (
        "Wash and drain the spinach.",
        "Heat the listed oil in a pan.",
        "Add the spinach and toss until wilted and tender.",
        "Serve warm."
    ),
    "Mixed Vegetables": (
        "Wash and cut the carrots and beans into even pieces.",
        "Add the peas and steam or boil the vegetables until tender.",
        "Drain the excess water and serve warm."
    ),
    "Broccoli": (
        "Wash the broccoli and separate into florets.",
        "Steam the florets until tender-crisp.",
        "Drain and serve warm."
    ),
    "Carrot Salad": (
        "Wash and peel the carrots if needed.",
        "Grate or thinly slice them into a clean bowl.",
        "Squeeze the listed lemon over the carrots and toss."
    ),
    "Tomato Salad": (
        "Wash the tomatoes under running water.",
        "Slice or dice them using a clean knife and board.",
        "Serve fresh in a clean bowl."
    ),
    "Banana": (
        "Peel the banana.",
        "Slice if desired, then serve fresh."
    ),
    "Apple": (
        "Wash the apple under running water.",
        "Remove the core, slice if desired, and serve."
    ),
    "Curd": (
        "Use fresh curd made from pasteurized milk and kept refrigerated.",
        "Spoon it into a clean serving bowl.",
        "Serve chilled alongside the meal."
    ),
    "Papaya": (
        "Wash the papaya before cutting.",
        "Slice it open, remove the seeds and peel the fruit.",
        "Cut the flesh into pieces and serve fresh."
    ),

    # ALSO SUPPORT LEGACY RECIPES FROM OLDER SAVED PLANS
    "Greek Yogurt Bowl": (
        "Spoon refrigerated pasteurized Greek yogurt into a bowl.",
        "Wash and add the berries.",
        "Top with the listed granola just before serving."
    ),
    "Scrambled Eggs with Spinach": (
        "Wash and chop the spinach; whisk the eggs.",
        "Heat the listed olive oil in a pan and soften the spinach.",
        "Add the eggs and stir until fully set at 71°C (160°F)."
    ),
    "Overnight Oats": (
        "Mix oats, almond milk and the listed protein powder in a clean container.",
        "Cover and refrigerate overnight.",
        "Stir before serving; keep refrigerated until ready to eat."
    ),
    "Grilled Chicken Salad": (
        "Grill the chicken breast until it reaches 74°C (165°F), using a separate board for raw chicken.",
        "Wash and chop the mixed greens and vegetables using clean utensils.",
        "Slice the cooked chicken and combine with the vegetables."
    ),
    "Quinoa Power Bowl": (
        "Rinse and cook the quinoa according to the package.",
        "Drain fully cooked black beans and wash the vegetables.",
        "Assemble the quinoa, beans and vegetables in a clean bowl."
    ),
    "Turkey Wrap": (
        "Use fully cooked turkey; if starting from raw turkey, cook it to 74°C (165°F).",
        "Spread the listed hummus on the tortilla.",
        "Add the turkey, roll and serve."
    ),
    "Beef Stir-fry": (
        "Cook the rice according to the package directions.",
        "Cut the whole-cut beef into strips using a separate board, and wash the vegetables.",
        "Stir-fry the beef and vegetables in a non-stick pan until the beef is cooked safely: 63°C (145°F) plus a 3-minute rest for whole cuts, or 71°C (160°F) for ground beef.",
        "Serve with the rice."
    ),
    "Yogurt and Fruit": (
        "Spoon fresh refrigerated pasteurized yogurt into a clean bowl.",
        "Wash or peel the listed fruit and cut it into pieces.",
        "Combine and serve chilled."
    ),
    "Apple and Peanut Butter": (
        "Wash and slice the apple.",
        "Serve with the listed peanut butter as a dip."
    ),
    "Eggs and Toast": (
        "Cook the eggs until the whites and yolks are firm.",
        "Toast the listed whole wheat bread.",
        "Serve together."
    )
}

_LOOKUP = {name.casefold(): steps for name, steps in PREPARATION.items()}

def get_meal_preparation(recipe):
    """Return one numbered guide per dish, even for older cached plans."""
    name = str(recipe.get("base_name") or recipe.get("name") or "").strip()
    name = re.sub(r"\s*\(\s*\d+(?:\.\d+)?\s*x\s*serving\s*\)\s*$", "", name, flags=re.I)
    parts = [part.strip() for part in name.split(" + ") if part.strip()]
    result = []
    for part in parts:
        steps = _LOOKUP.get(part.casefold(), ())
        result.append({"dish": part, "steps": list(steps)})
    return result
