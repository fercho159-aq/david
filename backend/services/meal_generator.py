"""
FitPro Meal Plan Generator
Genera planes nutricionales personalizados con alimentos mexicanos/latinos reales.
"""
import random
from typing import List, Dict, Any

# ---------------------------------------------------------------------------
# BASE DE DATOS DE ALIMENTOS
# ---------------------------------------------------------------------------

FOOD_DB: Dict[str, Dict[str, List[Dict]]] = {
    "breakfast": {
        "muscle_gain": [
            {"name": "Avena con leche y plátano", "portion": "1 taza avena + 250ml leche + 1 plátano", "calories": 520, "protein_g": 20, "carbs_g": 85, "fats_g": 8},
            {"name": "Huevos revueltos con tortillas y frijoles", "portion": "4 huevos + 2 tortillas + 1/2 taza frijoles", "calories": 580, "protein_g": 35, "carbs_g": 55, "fats_g": 18},
            {"name": "Omelet de claras con queso panela y avena", "portion": "6 claras + 60g panela + 1 taza avena", "calories": 540, "protein_g": 45, "carbs_g": 52, "fats_g": 12},
            {"name": "Licuado de proteína con avena y frutas", "portion": "1 scoop proteína + 1 taza avena + 1 taza mango + leche", "calories": 600, "protein_g": 38, "carbs_g": 78, "fats_g": 9},
            {"name": "Enfrijoladas con huevo y tortillas de maíz", "portion": "3 tortillas + 2 huevos + 1 taza frijoles + queso panela", "calories": 550, "protein_g": 32, "carbs_g": 65, "fats_g": 14},
            {"name": "Chilaquiles rojos con huevo y pollo", "portion": "2 tazas totopos + salsa roja + 2 huevos + 100g pollo", "calories": 620, "protein_g": 40, "carbs_g": 60, "fats_g": 16},
            {"name": "Molletes con frijoles y huevo", "portion": "2 molletes + frijoles + 2 huevos + pico de gallo", "calories": 490, "protein_g": 28, "carbs_g": 62, "fats_g": 12},
        ],
        "fat_loss": [
            {"name": "Claras de huevo con espinacas y chile", "portion": "6 claras + 2 tazas espinacas + 1 tortilla integral", "calories": 240, "protein_g": 32, "carbs_g": 18, "fats_g": 4},
            {"name": "Yogur griego con nopal y linaza", "portion": "1 taza yogur + 1/2 taza nopal + 1 cda linaza + fresas", "calories": 210, "protein_g": 20, "carbs_g": 22, "fats_g": 4},
            {"name": "Avena con proteína y fresas", "portion": "1/2 taza avena + 1 scoop proteína + 1 taza fresas", "calories": 300, "protein_g": 30, "carbs_g": 35, "fats_g": 4},
            {"name": "Huevos al vapor con verduras", "portion": "3 huevos al vapor + 2 tazas verduras mixtas salteadas", "calories": 280, "protein_g": 22, "carbs_g": 14, "fats_g": 12},
            {"name": "Licuado verde con proteína", "portion": "1 taza espinacas + 1 pepino + nopal + 1 scoop proteína + agua", "calories": 170, "protein_g": 25, "carbs_g": 12, "fats_g": 2},
            {"name": "Omelet de nopal con champiñones", "portion": "3 huevos + 1 nopal + 1 taza champiñones + jitomate", "calories": 260, "protein_g": 24, "carbs_g": 10, "fats_g": 14},
            {"name": "Tostada de jícama con atún", "portion": "2 rodajas jícama + 1 lata atún en agua + limón y chile", "calories": 190, "protein_g": 28, "carbs_g": 14, "fats_g": 2},
        ],
        "general": [
            {"name": "Huevos a la mexicana", "portion": "3 huevos + jitomate + cebolla + chile + 1 tortilla", "calories": 360, "protein_g": 24, "carbs_g": 28, "fats_g": 15},
            {"name": "Avena con frutas de temporada", "portion": "1 taza avena + 1/2 taza mango + 1/2 taza papaya + miel", "calories": 380, "protein_g": 12, "carbs_g": 72, "fats_g": 5},
            {"name": "Pan integral con aguacate y huevo", "portion": "2 rebanadas pan integral + 1/4 aguacate + 2 huevos", "calories": 420, "protein_g": 22, "carbs_g": 38, "fats_g": 18},
        ],
    },
    "snack": {
        "muscle_gain": [
            {"name": "Licuado de proteína con leche", "portion": "1 scoop proteína + 300ml leche entera", "calories": 350, "protein_g": 35, "carbs_g": 28, "fats_g": 8},
            {"name": "Queso panela con nueces y plátano", "portion": "100g panela + 30g nueces + 1 plátano", "calories": 420, "protein_g": 22, "carbs_g": 38, "fats_g": 18},
            {"name": "Pan de centeno con mantequilla de cacahuate", "portion": "2 rebanadas pan + 2 cdas crema de cacahuate + miel", "calories": 380, "protein_g": 14, "carbs_g": 44, "fats_g": 16},
            {"name": "Yogur griego con granola y miel", "portion": "1 taza yogur griego + 1/4 taza granola + 1 cda miel", "calories": 340, "protein_g": 24, "carbs_g": 42, "fats_g": 6},
            {"name": "Tuna con galletas integrales y aguacate", "portion": "1 lata tuna + 8 galletas integrales + 1/4 aguacate", "calories": 320, "protein_g": 28, "carbs_g": 28, "fats_g": 10},
            {"name": "Elote cocido con queso y chile", "portion": "1 elote + 30g queso cotija + chile en polvo + limón", "calories": 280, "protein_g": 10, "carbs_g": 48, "fats_g": 8},
        ],
        "fat_loss": [
            {"name": "Jícama con limón y chile", "portion": "1 taza jícama + limón + chile", "calories": 80, "protein_g": 2, "carbs_g": 18, "fats_g": 0},
            {"name": "Pepino con chamoy y limón", "portion": "1 pepino grande + 1 cda chamoy light + limón", "calories": 60, "protein_g": 2, "carbs_g": 12, "fats_g": 0},
            {"name": "Yogur griego natural sin azúcar", "portion": "1 taza yogur griego 0% grasa", "calories": 100, "protein_g": 18, "carbs_g": 6, "fats_g": 0},
            {"name": "Almendras y fresas", "portion": "20 almendras + 1 taza fresas", "calories": 180, "protein_g": 6, "carbs_g": 16, "fats_g": 12},
            {"name": "Nopal crudo con limón", "portion": "2 nopales + limón + sal", "calories": 40, "protein_g": 2, "carbs_g": 8, "fats_g": 0},
            {"name": "Proteína en agua con hielo", "portion": "1 scoop proteína + 300ml agua fría", "calories": 120, "protein_g": 25, "carbs_g": 3, "fats_g": 1},
        ],
        "general": [
            {"name": "Manzana con mantequilla de cacahuate", "portion": "1 manzana + 1.5 cdas crema de cacahuate", "calories": 220, "protein_g": 6, "carbs_g": 32, "fats_g": 9},
            {"name": "Guacamole con verduras crudas", "portion": "1/4 aguacate + zanahoria + apio + pepino", "calories": 160, "protein_g": 3, "carbs_g": 14, "fats_g": 10},
        ],
    },
    "lunch": {
        "muscle_gain": [
            {"name": "Pechuga de pollo a la plancha con arroz y frijoles", "portion": "200g pollo + 1 taza arroz + 1/2 taza frijoles + ensalada", "calories": 680, "protein_g": 58, "carbs_g": 72, "fats_g": 12},
            {"name": "Carne de res magra con pasta integral y verduras", "portion": "180g res magra + 1 taza pasta integral + 1 taza brócoli", "calories": 720, "protein_g": 52, "carbs_g": 76, "fats_g": 16},
            {"name": "Tacos de pollo con tortillas de maíz", "portion": "3 tacos de pollo + cebolla + cilantro + salsa verde", "calories": 640, "protein_g": 48, "carbs_g": 68, "fats_g": 14},
            {"name": "Pescado al mojo de ajo con arroz", "portion": "200g filete blanco + 1 taza arroz + 1 taza chayote", "calories": 590, "protein_g": 50, "carbs_g": 64, "fats_g": 10},
            {"name": "Pozole rojo de pollo", "portion": "2 tazas pozole + 150g pollo + orégano + rábano + lechuga", "calories": 540, "protein_g": 42, "carbs_g": 58, "fats_g": 10},
            {"name": "Sopa de lentejas con nopal y chile", "portion": "2 tazas sopa de lentejas + nopal + chile + zanahoria", "calories": 460, "protein_g": 30, "carbs_g": 62, "fats_g": 6},
            {"name": "Milanesa de pollo al horno con verduras", "portion": "180g milanesa + 1 taza ejotes + 1 taza zanahoria + papa", "calories": 620, "protein_g": 50, "carbs_g": 52, "fats_g": 14},
        ],
        "fat_loss": [
            {"name": "Ensalada de atún con aguacate y verduras", "portion": "1 lata atún + 1/4 aguacate + lechuga + jitomate + pepino", "calories": 280, "protein_g": 34, "carbs_g": 14, "fats_g": 10},
            {"name": "Pechuga al vapor con brócoli y ejotes", "portion": "180g pechuga + 2 tazas brócoli + 1 taza ejotes", "calories": 300, "protein_g": 45, "carbs_g": 18, "fats_g": 5},
            {"name": "Caldo de pollo desgrasado con verduras", "portion": "2 tazas caldo + 150g pollo + chayote + calabaza + ejotes", "calories": 280, "protein_g": 35, "carbs_g": 22, "fats_g": 4},
            {"name": "Sashimi de atún con ensalada de nopal", "portion": "150g atún fresco + 2 nopales + pepino + chile + limón", "calories": 220, "protein_g": 36, "carbs_g": 8, "fats_g": 3},
            {"name": "Tacos de canasta de pollo y nopal (sin tortilla)", "portion": "200g pollo + 2 nopales + salsa verde + lechuga iceberg", "calories": 260, "protein_g": 40, "carbs_g": 12, "fats_g": 5},
            {"name": "Ensalada de quinoa con verduras y pollo", "portion": "1/2 taza quinoa + 150g pollo + pimiento + pepino + jícama", "calories": 340, "protein_g": 38, "carbs_g": 32, "fats_g": 6},
            {"name": "Sopa de verduras con claras de huevo", "portion": "2 tazas sopa + 4 claras + chayote + calabaza + jitomate", "calories": 220, "protein_g": 20, "carbs_g": 24, "fats_g": 2},
        ],
        "general": [
            {"name": "Enchiladas verdes con pollo", "portion": "3 enchiladas + 100g pollo + crema + queso + lechuga", "calories": 520, "protein_g": 30, "carbs_g": 52, "fats_g": 20},
            {"name": "Carne asada con tortillas y guacamole", "portion": "150g carne + 2 tortillas + 1/4 aguacate + cebollita", "calories": 580, "protein_g": 42, "carbs_g": 38, "fats_g": 22},
        ],
    },
    "dinner": {
        "muscle_gain": [
            {"name": "Filete de salmón con camote y espárragos", "portion": "180g salmón + 1 camote mediano + 1 taza espárragos", "calories": 560, "protein_g": 46, "carbs_g": 46, "fats_g": 16},
            {"name": "Pechuga al horno con quinoa y verduras", "portion": "180g pechuga + 3/4 taza quinoa + 1 taza brócoli", "calories": 520, "protein_g": 52, "carbs_g": 48, "fats_g": 8},
            {"name": "Res molida con verduras y arroz integral", "portion": "150g res magra molida + 3/4 taza arroz integral + calabaza", "calories": 580, "protein_g": 44, "carbs_g": 55, "fats_g": 14},
            {"name": "Tiritas de pollo con papas al horno y ensalada", "portion": "180g pollo + 1 papa + 2 tazas lechuga + jitomate", "calories": 490, "protein_g": 46, "carbs_g": 48, "fats_g": 8},
            {"name": "Camarones salteados con arroz y brócoli", "portion": "200g camarones + 3/4 taza arroz + 1 taza brócoli + ajo", "calories": 460, "protein_g": 44, "carbs_g": 48, "fats_g": 6},
        ],
        "fat_loss": [
            {"name": "Pechuga a la plancha con ensalada de nopal", "portion": "150g pechuga + 3 nopales + jitomate + cebolla + limón", "calories": 220, "protein_g": 38, "carbs_g": 10, "fats_g": 3},
            {"name": "Tilapia al limón con espinacas salteadas", "portion": "180g tilapia + 2 tazas espinacas + ajo + limón", "calories": 210, "protein_g": 38, "carbs_g": 6, "fats_g": 4},
            {"name": "Claras de huevo con champiñones y espinacas", "portion": "5 claras + 1 taza champiñones + 2 tazas espinacas + ajo", "calories": 160, "protein_g": 24, "carbs_g": 8, "fats_g": 2},
            {"name": "Sopa de pollo con verduras sin grasa", "portion": "1.5 tazas caldo + 120g pollo + calabaza + chayote + cilantro", "calories": 200, "protein_g": 28, "carbs_g": 16, "fats_g": 2},
            {"name": "Atún en agua con aguacate y pepino", "portion": "1 lata atún + 1/4 aguacate + 1 pepino + limón + chile", "calories": 210, "protein_g": 30, "carbs_g": 8, "fats_g": 8},
            {"name": "Ensalada de pollo con aderezo de limón", "portion": "150g pollo + lechuga + jitomate + pepino + zanahoria + limón", "calories": 230, "protein_g": 36, "carbs_g": 12, "fats_g": 4},
            {"name": "Ceviche de camarón light", "portion": "150g camarón + jitomate + pepino + cebolla + limón + cilantro", "calories": 180, "protein_g": 28, "carbs_g": 12, "fats_g": 2},
        ],
        "general": [
            {"name": "Pollo en salsa de tomate con verduras", "portion": "160g pollo + 1.5 tazas salsa + calabaza + zanahoria + cebolla", "calories": 350, "protein_g": 38, "carbs_g": 24, "fats_g": 8},
            {"name": "Tortitas de atún con ensalada", "portion": "2 tortitas de atún + 2 tazas ensalada + vinagreta", "calories": 320, "protein_g": 30, "carbs_g": 22, "fats_g": 10},
        ],
    },
}


# ---------------------------------------------------------------------------
# Suplementos por objetivo
# ---------------------------------------------------------------------------

def get_supplements(objective: str) -> List[Dict[str, str]]:
    """Retorna lista de suplementos recomendados según el objetivo."""
    base_supplements = [
        {
            "name": "Creatina monohidrato",
            "dose": "5g diarios",
            "timing": "En cualquier momento del día, consistencia diaria es lo más importante",
            "benefit": "Aumenta la fuerza, la potencia muscular y la recuperación. Suplemento más respaldado científicamente.",
        },
        {
            "name": "Vitamina D3",
            "dose": "2000-4000 UI diarias",
            "timing": "Con el desayuno junto a una fuente de grasa",
            "benefit": "Esencial para la salud ósea, función inmune, síntesis hormonal y recuperación muscular.",
        },
        {
            "name": "Omega-3 (EPA/DHA)",
            "dose": "2-3g diarios",
            "timing": "Con las comidas principales para evitar el reflujo",
            "benefit": "Reduce la inflamación, mejora la salud cardiovascular y apoya la recuperación muscular.",
        },
    ]

    objective_supplements = {
        "muscle_gain": [
            {
                "name": "Proteína de suero (Whey Protein)",
                "dose": "25-35g por toma",
                "timing": "Post-entrenamiento (dentro de los 30-45 minutos)",
                "benefit": "Estimula la síntesis proteica muscular. Ideal para alcanzar los requerimientos proteicos diarios.",
            },
            {
                "name": "HMB (Beta-Hidroxi Beta-Metilbutirato)",
                "dose": "3g diarios divididos en 3 tomas",
                "timing": "Con las comidas",
                "benefit": "Reduce el catabolismo muscular y acelera la recuperación. Especialmente útil en fases de volumen.",
            },
        ],
        "fat_loss": [
            {
                "name": "L-Carnitina",
                "dose": "1500-2000mg",
                "timing": "30 minutos antes del entrenamiento cardiovascular",
                "benefit": "Facilita el transporte de ácidos grasos a la mitocondria para su oxidación como combustible.",
            },
            {
                "name": "Proteína de suero (Whey Protein)",
                "dose": "25-30g por toma",
                "timing": "Post-entrenamiento o como sustituto de snack",
                "benefit": "Preserva la masa muscular durante el déficit calórico y aumenta la saciedad.",
            },
        ],
        "visceral_reduction": [
            {
                "name": "Berberina",
                "dose": "500mg con las 3 comidas principales",
                "timing": "Con el desayuno, almuerzo y cena",
                "benefit": "Mejora la sensibilidad a la insulina, reduce la glucemia y favorece la pérdida de grasa visceral.",
            },
            {
                "name": "Probióticos",
                "dose": "10-30 mil millones de UFC",
                "timing": "En ayunas o antes de dormir",
                "benefit": "Mejora la microbiota intestinal, reduce la inflamación y puede contribuir a la reducción de la grasa visceral.",
            },
        ],
        "muscle_definition": [
            {
                "name": "Proteína de suero isolada (Whey Isolate)",
                "dose": "25-30g por toma",
                "timing": "Post-entrenamiento",
                "benefit": "Baja en carbohidratos y grasas. Ideal durante fases de definición para cubrir requerimientos proteicos sin exceso calórico.",
            },
            {
                "name": "BCAA (Aminoácidos de cadena ramificada)",
                "dose": "5-10g",
                "timing": "Durante el entrenamiento o en ayunas",
                "benefit": "Preserva la masa muscular durante entrenamientos de alta intensidad y en ayunas.",
            },
        ],
        "fitness": [
            {
                "name": "Magnesio glicinato",
                "dose": "300-400mg",
                "timing": "30-60 minutos antes de dormir",
                "benefit": "Mejora la calidad del sueño, reduce calambres musculares y apoya la recuperación.",
            },
        ],
        "health": [
            {
                "name": "Multivitamínico completo",
                "dose": "1 tableta diaria",
                "timing": "Con el desayuno",
                "benefit": "Cubre posibles deficiencias nutricionales y apoya todas las funciones fisiológicas.",
            },
            {
                "name": "Cúrcuma con piperina",
                "dose": "500-1000mg",
                "timing": "Con una comida que contenga grasa",
                "benefit": "Potente antiinflamatorio natural. Mejora la salud articular, cardiovascular y digestiva.",
            },
        ],
    }

    supplements = base_supplements.copy()
    supplements.extend(objective_supplements.get(objective, objective_supplements["fitness"]))
    return supplements


# ---------------------------------------------------------------------------
# Cálculo de macros
# ---------------------------------------------------------------------------

def calculate_macros(calories: int, objective: str, weight_kg: float) -> Dict[str, float]:
    """Calcula la distribución de macronutrientes."""
    if objective in ("muscle_gain",):
        protein_g = round(weight_kg * 2.0, 1)
        fats_g = round(weight_kg * 0.8, 1)
    elif objective in ("fat_loss", "visceral_reduction"):
        protein_g = round(weight_kg * 2.2, 1)
        fats_g = round(weight_kg * 0.7, 1)
    elif objective == "muscle_definition":
        protein_g = round(weight_kg * 2.1, 1)
        fats_g = round(weight_kg * 0.75, 1)
    else:
        protein_g = round(weight_kg * 1.8, 1)
        fats_g = round(weight_kg * 0.8, 1)

    protein_cals = protein_g * 4
    fat_cals = fats_g * 9
    remaining = calories - protein_cals - fat_cals
    carbs_g = round(max(50, remaining / 4), 1)

    return {"protein_g": protein_g, "carbs_g": carbs_g, "fats_g": fats_g}


# ---------------------------------------------------------------------------
# Generador de plan alimentario
# ---------------------------------------------------------------------------

def _get_meal(category: str, objective: str) -> Dict:
    """Selecciona una comida de la base de datos."""
    cat_db = FOOD_DB.get(category, {})
    options = cat_db.get(objective, []) or cat_db.get("general", [])
    if not options:
        for key in cat_db:
            options = cat_db[key]
            if options:
                break
    return random.choice(options) if options else {
        "name": "Comida balanceada", "portion": "Porción estándar",
        "calories": 300, "protein_g": 25, "carbs_g": 30, "fats_g": 8
    }


def generate_meal_plan(
    user: dict,
    calories: int,
    protein_g: float,
    carbs_g: float,
    fats_g: float,
) -> dict:
    """
    Genera un plan alimentario completo de 7 días con variación diaria.
    Incluye desayuno, colación matutina, almuerzo, colación vespertina y cena.
    """
    objectives_raw = user.get("objectives") or "fitness"
    obj_list = [o.strip() for o in objectives_raw.split(",") if o.strip()]
    primary_obj = obj_list[0] if obj_list else "fitness"
    weight_kg = user.get("weight_kg") or 70.0

    supplements = get_supplements(primary_obj)

    days_of_week = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
    weekly_plan = []

    for day_name in days_of_week:
        breakfast = _get_meal("breakfast", primary_obj)
        snack_am = _get_meal("snack", primary_obj)
        lunch = _get_meal("lunch", primary_obj)
        snack_pm = _get_meal("snack", primary_obj)
        dinner = _get_meal("dinner", primary_obj)

        day_calories = breakfast["calories"] + snack_am["calories"] + lunch["calories"] + snack_pm["calories"] + dinner["calories"]
        day_protein = breakfast["protein_g"] + snack_am["protein_g"] + lunch["protein_g"] + snack_pm["protein_g"] + dinner["protein_g"]
        day_carbs = breakfast["carbs_g"] + snack_am["carbs_g"] + lunch["carbs_g"] + snack_pm["carbs_g"] + dinner["carbs_g"]
        day_fats = breakfast["fats_g"] + snack_am["fats_g"] + lunch["fats_g"] + snack_pm["fats_g"] + dinner["fats_g"]

        weekly_plan.append({
            "day": day_name,
            "meals": {
                "desayuno": {
                    "name": breakfast["name"],
                    "portion": breakfast["portion"],
                    "calories": breakfast["calories"],
                    "macros": {"protein_g": breakfast["protein_g"], "carbs_g": breakfast["carbs_g"], "fats_g": breakfast["fats_g"]},
                    "time": "7:00 - 8:00 AM",
                },
                "colacion_matutina": {
                    "name": snack_am["name"],
                    "portion": snack_am["portion"],
                    "calories": snack_am["calories"],
                    "macros": {"protein_g": snack_am["protein_g"], "carbs_g": snack_am["carbs_g"], "fats_g": snack_am["fats_g"]},
                    "time": "10:30 - 11:00 AM",
                },
                "almuerzo": {
                    "name": lunch["name"],
                    "portion": lunch["portion"],
                    "calories": lunch["calories"],
                    "macros": {"protein_g": lunch["protein_g"], "carbs_g": lunch["carbs_g"], "fats_g": lunch["fats_g"]},
                    "time": "1:30 - 2:30 PM",
                },
                "colacion_vespertina": {
                    "name": snack_pm["name"],
                    "portion": snack_pm["portion"],
                    "calories": snack_pm["calories"],
                    "macros": {"protein_g": snack_pm["protein_g"], "carbs_g": snack_pm["carbs_g"], "fats_g": snack_pm["fats_g"]},
                    "time": "5:00 - 5:30 PM",
                },
                "cena": {
                    "name": dinner["name"],
                    "portion": dinner["portion"],
                    "calories": dinner["calories"],
                    "macros": {"protein_g": dinner["protein_g"], "carbs_g": dinner["carbs_g"], "fats_g": dinner["fats_g"]},
                    "time": "7:30 - 8:30 PM",
                },
            },
            "daily_totals": {
                "calories": day_calories,
                "protein_g": round(day_protein, 1),
                "carbs_g": round(day_carbs, 1),
                "fats_g": round(day_fats, 1),
            },
        })

    disclaimer = (
        "AVISO LEGAL Y MÉDICO:\n"
        "Este plan alimentario ha sido generado de forma personalizada por el sistema de inteligencia "
        "artificial de FitPro basándose en tus datos corporales y objetivos. Sin embargo, NO sustituye "
        "la consulta con un médico, nutriólogo certificado o profesional de la salud. Se recomienda "
        "encarecidamente consultar con un especialista antes de iniciar cualquier cambio drástico en tu "
        "alimentación, especialmente si padeces condiciones médicas como diabetes, hipertensión, "
        "enfermedad renal, trastornos de la alimentación u otras condiciones crónicas.\n\n"
        "Las porciones son estimadas y los valores nutricionales pueden variar según la preparación "
        "y las marcas de los alimentos. Ajusta las porciones según tu evolución y bajo la guía de "
        "tu entrenador o nutriólogo asignado en FitPro."
    )

    hydration_guide = (
        f"GUÍA DE HIDRATACIÓN:\n"
        f"• Consumo mínimo de agua: {round(weight_kg * 35)} ml ({round(weight_kg * 35 / 1000, 1)} litros) al día\n"
        f"• Al despertar (en ayunas): 500 ml de agua tibia (optionally con limón)\n"
        f"• Antes de cada comida: 250 ml de agua\n"
        f"• Durante el entrenamiento: 500-750 ml\n"
        f"• Evitar bebidas azucaradas, refrescos y jugos comerciales\n"
        f"• El café y té sin azúcar están permitidos (máximo 2-3 tazas al día)"
    )

    return {
        "objective": primary_obj,
        "target_calories": calories,
        "target_macros": {"protein_g": protein_g, "carbs_g": carbs_g, "fats_g": fats_g},
        "meal_frequency": "5 comidas al día (Desayuno, Colación AM, Almuerzo, Colación PM, Cena)",
        "weekly_plan": weekly_plan,
        "supplements": supplements,
        "hydration_guide": hydration_guide,
        "disclaimer": disclaimer,
        "general_nutrition_tips": [
            "Come despacio y mastica bien — mejora la digestión y la señal de saciedad.",
            "Prepara tus comidas con anticipación (meal prep) para evitar decisiones impulsivas.",
            "Lee las etiquetas nutricionales — aprende a identificar azúcares ocultos y grasas trans.",
            "No saltes comidas — mantener el metabolismo activo es clave para tus objetivos.",
            "Los alimentos integrales y naturales siempre serán superiores a los procesados.",
            "El 80% de los resultados vienen de la consistencia en la dieta, no de la perfección.",
        ],
    }
