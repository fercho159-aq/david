"""
FitPro AI Body Analysis Engine
Utiliza fórmulas médicas reconocidas para generar diagnósticos profesionales en español.
"""
from typing import Tuple


# ---------------------------------------------------------------------------
# BMI
# ---------------------------------------------------------------------------

def calculate_bmi(weight_kg: float, height_cm: float) -> Tuple[float, str]:
    """
    Calcula el Índice de Masa Corporal (IMC) y su categoría.
    Fórmula: IMC = peso(kg) / altura(m)²
    """
    height_m = height_cm / 100.0
    bmi = weight_kg / (height_m ** 2)
    bmi = round(bmi, 2)

    if bmi < 18.5:
        category = "Bajo peso"
    elif bmi < 25.0:
        category = "Normal"
    elif bmi < 30.0:
        category = "Sobrepeso"
    elif bmi < 35.0:
        category = "Obesidad I"
    elif bmi < 40.0:
        category = "Obesidad II"
    else:
        category = "Obesidad III"

    return bmi, category


# ---------------------------------------------------------------------------
# Peso recomendado — Fórmula de Devine
# ---------------------------------------------------------------------------

def calculate_recommended_weight(height_cm: float, sex: str) -> float:
    """
    Calcula el peso ideal utilizando la fórmula de Devine.
    Hombres: 50 + 2.3 * (pulgadas por encima de 5 pies)
    Mujeres:  45.5 + 2.3 * (pulgadas por encima de 5 pies)
    """
    height_inches = height_cm / 2.54
    inches_over_5ft = max(0, height_inches - 60)

    if sex and sex.upper() == "M":
        rec_weight = 50 + 2.3 * inches_over_5ft
    else:
        rec_weight = 45.5 + 2.3 * inches_over_5ft

    return round(rec_weight, 1)


# ---------------------------------------------------------------------------
# TMB — Harris-Benedict Revisada (Mifflin-St Jeor)
# ---------------------------------------------------------------------------

def calculate_bmr(weight_kg: float, height_cm: float, age: int, sex: str) -> float:
    """
    Calcula la Tasa Metabólica Basal (TMB) con la ecuación de Mifflin-St Jeor.
    Hombres: (10 × peso) + (6.25 × altura) − (5 × edad) + 5
    Mujeres: (10 × peso) + (6.25 × altura) − (5 × edad) − 161
    """
    bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age)
    if sex and sex.upper() == "M":
        bmr += 5
    else:
        bmr -= 161
    return round(bmr, 2)


# ---------------------------------------------------------------------------
# TDEE
# ---------------------------------------------------------------------------

ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very_active": 1.9,
}


def calculate_tdee(bmr: float, activity_level: str) -> float:
    """
    Calcula el Gasto Energético Total Diario (TDEE).
    TDEE = TMB × factor de actividad
    """
    multiplier = ACTIVITY_MULTIPLIERS.get(activity_level, 1.375)
    return round(bmr * multiplier, 2)


# ---------------------------------------------------------------------------
# Calorías objetivo y macros
# ---------------------------------------------------------------------------

def calculate_target_calories(
    tdee: float, objectives: str, weight_kg: float
) -> Tuple[int, float, float, float]:
    """
    Calcula las calorías objetivo y distribución de macronutrientes
    según los objetivos del usuario.
    Retorna: (calorías, proteína_g, carbohidratos_g, grasas_g)
    """
    obj_list = [o.strip() for o in objectives.split(",") if o.strip()] if objectives else []
    primary = obj_list[0] if obj_list else "fitness"

    # Ajuste calórico
    if primary == "muscle_gain":
        calories = int(tdee + 300)
        protein_g = round(weight_kg * 2.0, 1)
    elif primary == "fat_loss":
        calories = int(max(1200, tdee - 400))
        protein_g = round(weight_kg * 2.2, 1)
    elif primary in ("visceral_reduction", "fitness"):
        calories = int(tdee - 200)
        protein_g = round(weight_kg * 1.8, 1)
    elif primary == "muscle_definition":
        calories = int(tdee - 150)
        protein_g = round(weight_kg * 2.1, 1)
    elif primary == "health":
        calories = int(tdee)
        protein_g = round(weight_kg * 1.6, 1)
    else:
        calories = int(tdee)
        protein_g = round(weight_kg * 1.8, 1)

    # Grasas: 0.8 g/kg
    fats_g = round(weight_kg * 0.8, 1)

    # Carbohidratos: calorías restantes / 4
    protein_cals = protein_g * 4
    fat_cals = fats_g * 9
    remaining = calories - protein_cals - fat_cals
    carbs_g = round(max(50, remaining / 4), 1)

    return calories, protein_g, carbs_g, fats_g


# ---------------------------------------------------------------------------
# Clasificaciones corporales
# ---------------------------------------------------------------------------

def classify_body_fat(fat_pct: float, sex: str) -> str:
    """Clasifica el porcentaje de grasa corporal según sexo."""
    if sex and sex.upper() == "M":
        if fat_pct < 5:
            return "Muy bajo"
        elif fat_pct < 9:
            return "Esencial"
        elif fat_pct < 14:
            return "Atlético"
        elif fat_pct < 18:
            return "Fitness"
        elif fat_pct < 25:
            return "Aceptable"
        else:
            return "Obesidad"
    else:
        if fat_pct < 10:
            return "Muy bajo"
        elif fat_pct < 14:
            return "Esencial"
        elif fat_pct < 21:
            return "Atlético"
        elif fat_pct < 25:
            return "Fitness"
        elif fat_pct < 32:
            return "Aceptable"
        else:
            return "Obesidad"


def classify_muscle_level(muscle_mass: float, weight_kg: float, sex: str) -> str:
    """Clasifica el nivel de masa muscular en relación al peso corporal."""
    if weight_kg == 0:
        return "Moderado"
    ratio = (muscle_mass / weight_kg) * 100

    if sex and sex.upper() == "M":
        if ratio < 33:
            return "Bajo"
        elif ratio < 40:
            return "Moderado"
        elif ratio < 45:
            return "Óptimo"
        else:
            return "Alto"
    else:
        if ratio < 28:
            return "Bajo"
        elif ratio < 34:
            return "Moderado"
        elif ratio < 39:
            return "Óptimo"
        else:
            return "Alto"


def classify_visceral_risk(visceral_fat: int) -> str:
    """Clasifica el riesgo de grasa visceral según nivel de tanita."""
    if visceral_fat <= 4:
        return "Normal"
    elif visceral_fat <= 8:
        return "Elevado"
    elif visceral_fat <= 12:
        return "Alto"
    else:
        return "Muy alto"


# ---------------------------------------------------------------------------
# Diagnóstico completo
# ---------------------------------------------------------------------------

def generate_diagnosis(
    user_data: dict,
    bmi: float,
    bmi_category: str,
    target_calories: int,
    fat_classification: str,
    muscle_level: str,
    visceral_risk: str,
) -> dict:
    """
    Genera un diagnóstico completo y profesional en español basado en todos
    los parámetros corporales del usuario.
    """
    name = user_data.get("full_name", "el usuario").split()[0] if user_data.get("full_name") else "el usuario"
    objectives_raw = user_data.get("objectives", "fitness")
    obj_list = [o.strip() for o in objectives_raw.split(",") if o.strip()] if objectives_raw else ["fitness"]
    primary_obj = obj_list[0]
    experience = user_data.get("experience", "beginner")
    sex = user_data.get("sex", "M")
    weight_kg = user_data.get("weight_kg", 75)
    height_cm = user_data.get("height_cm", 170)
    age = user_data.get("age", 25)

    # --- Diagnóstico textual ---
    diagnosis_parts = []

    # Sección 1: Estado general
    if bmi_category == "Normal":
        estado_general = (
            f"Tras un análisis exhaustivo de los parámetros corporales de {name}, se determina que su "
            f"Índice de Masa Corporal (IMC) de {bmi:.1f} kg/m² se encuentra dentro del rango de peso normal, "
            f"lo que representa una base sólida para optimizar su composición corporal. Sin embargo, el IMC "
            f"es solo un indicador general y debe interpretarse en conjunto con el porcentaje de grasa, la masa "
            f"muscular y la grasa visceral, que son parámetros más precisos del estado de salud metabólica."
        )
    elif bmi_category in ("Sobrepeso", "Obesidad I"):
        estado_general = (
            f"El análisis de composición corporal de {name} revela un IMC de {bmi:.1f} kg/m², "
            f"clasificado como {bmi_category}. Esto indica un exceso de peso que, combinado con "
            f"un porcentaje de grasa de clasificación '{fat_classification}' y una grasa visceral de nivel "
            f"'{visceral_risk}', representa un riesgo metabólico que debe ser abordado de manera estructurada "
            f"y progresiva. La buena noticia es que con el programa personalizado diseñado para {name}, "
            f"los cambios serán visibles en las primeras 4-6 semanas."
        )
    elif bmi_category in ("Obesidad II", "Obesidad III"):
        estado_general = (
            f"El perfil metabólico de {name} muestra un IMC de {bmi:.1f} kg/m² correspondiente a {bmi_category}. "
            f"Este nivel de exceso de peso, junto con la grasa visceral en nivel '{visceral_risk}', "
            f"representa un riesgo cardiovascular y metabólico significativo. Se recomienda comenzar con "
            f"el programa de forma gradual, priorizando la salud articular y cardiovascular. El equipo de "
            f"FitPro estará contigo en cada paso del camino hacia una vida más saludable."
        )
    elif bmi_category == "Bajo peso":
        estado_general = (
            f"El análisis de {name} muestra un IMC de {bmi:.1f} kg/m², lo que indica bajo peso. "
            f"Este perfil, combinado con un nivel de masa muscular '{muscle_level}', sugiere la necesidad "
            f"de un programa enfocado en el incremento de masa muscular magra y el aumento de la densidad "
            f"calórica de la dieta. Con el plan personalizado de FitPro, alcanzarás un peso saludable "
            f"de forma estructurada y sostenible."
        )
    else:
        estado_general = (
            f"El análisis de composición corporal de {name} con IMC de {bmi:.1f} kg/m² "
            f"({bmi_category}) ha sido procesado. Tu programa personalizado ha sido diseñado "
            f"específicamente para llevar tu cuerpo al estado óptimo de salud y rendimiento."
        )

    diagnosis_parts.append(estado_general)

    # Sección 2: Composición corporal detallada
    fat_pct = user_data.get("body_fat_pct", 20)
    muscle_mass = user_data.get("muscle_mass", 30)
    visceral_fat_val = user_data.get("visceral_fat", 5)
    waist_cm = user_data.get("waist_cm", 85)
    hip_cm = user_data.get("hip_cm", 95)

    # Índice cintura-cadera
    whr = round(waist_cm / hip_cm, 2) if hip_cm and hip_cm > 0 else 0
    whr_risk = "bajo" if (sex == "M" and whr < 0.95) or (sex == "F" and whr < 0.85) else "moderado a alto"

    composicion = (
        f"\n\nANÁLISIS DE COMPOSICIÓN CORPORAL DETALLADO:\n"
        f"• Porcentaje de grasa corporal: {fat_pct}% — Clasificación: {fat_classification}\n"
        f"• Masa muscular: {muscle_mass} kg — Nivel: {muscle_level}\n"
        f"• Grasa visceral: {visceral_fat_val} — Riesgo: {visceral_risk}\n"
        f"• Índice cintura-cadera: {whr} — Riesgo cardiovascular: {whr_risk}\n"
        f"• Circunferencia de cintura: {waist_cm} cm\n"
        f"\n"
        f"La grasa visceral, ubicada alrededor de los órganos internos, es el parámetro más "
        f"crítico desde el punto de vista metabólico. Un nivel de {visceral_risk.lower()} implica que "
        f"tu plan nutricional y de entrenamiento han sido diseñados con especial énfasis en la "
        f"reducción de este tipo de grasa, ya que está directamente relacionada con el riesgo de "
        f"síndrome metabólico, diabetes tipo 2 y enfermedades cardiovasculares."
    )
    diagnosis_parts.append(composicion)

    # Sección 3: Objetivos y estrategia
    obj_texts = {
        "muscle_gain": (
            "ESTRATEGIA PARA GANANCIA MUSCULAR:\n"
            "Tu programa está diseñado bajo el principio de supercompensación muscular. "
            "El entrenamiento de resistencia progresiva, combinado con un superávit calórico controlado "
            f"de {target_calories} kcal/día, estimulará la síntesis proteica y el anabolismo muscular. "
            "La clave es la progresión continua de cargas y el descanso óptimo entre sesiones."
        ),
        "fat_loss": (
            "ESTRATEGIA PARA PÉRDIDA DE GRASA:\n"
            "El protocolo de pérdida de grasa de FitPro combina un déficit calórico moderado "
            f"de {target_calories} kcal/día con entrenamiento de resistencia para preservar la masa muscular. "
            "Este enfoque es significativamente más efectivo que la dieta sola, ya que mantiene el metabolismo "
            "activo y mejora la sensibilidad a la insulina, acelerando la movilización de grasa."
        ),
        "visceral_reduction": (
            "ESTRATEGIA PARA REDUCCIÓN DE GRASA VISCERAL:\n"
            "La grasa visceral es metabolicamente activa y responde rápidamente al déficit calórico "
            "y al ejercicio aeróbico de intensidad moderada. Tu programa incluye sesiones de cardio LISS "
            "(Low Intensity Steady State) y HIIT estratégicamente distribuidas, junto con un plan nutricional "
            "antiinflamatorio que reducirá significativamente tus niveles de grasa visceral en 8-12 semanas."
        ),
        "muscle_definition": (
            "ESTRATEGIA PARA DEFINICIÓN MUSCULAR:\n"
            "La definición muscular requiere un balance perfecto entre la preservación de masa muscular "
            "y la reducción del porcentaje de grasa. Tu programa aplica técnicas de recomposición corporal "
            "con un ligero déficit calórico, alta ingesta proteica y entrenamiento de hipertrofia, "
            "permitiéndote perder grasa y mantener —e incluso ganar— masa muscular simultáneamente."
        ),
        "fitness": (
            "ESTRATEGIA PARA MEJORA DE CONDICIÓN FÍSICA:\n"
            "Tu programa de mejora de condición física general abarca todas las cualidades físicas: "
            "fuerza, resistencia, flexibilidad y coordinación. Este enfoque integral mejorará tu "
            "calidad de vida, reducirá el riesgo de lesiones y te preparará para cualquier actividad "
            "física o deportiva que desees realizar."
        ),
        "health": (
            "ESTRATEGIA PARA SALUD INTEGRAL:\n"
            "El programa de salud integral de FitPro va más allá de la estética. Nos enfocamos en "
            "optimizar tus marcadores de salud: presión arterial, perfil lipídico, glucemia, "
            "función cardiovascular y bienestar mental. El ejercicio regular y la nutrición adecuada "
            "son los medicamentos más poderosos que existen."
        ),
    }
    strategy_text = "\n\n" + obj_texts.get(primary_obj, obj_texts["fitness"])
    diagnosis_parts.append(strategy_text)

    # Sección 4: Nivel de experiencia
    experience_texts = {
        "beginner": (
            "\n\nCONSIDERACIONES PARA PRINCIPIANTE:\n"
            "Al encontrarte en la etapa inicial de tu entrenamiento, tu cuerpo tiene un potencial "
            "enorme para adaptarse rápidamente. Los principiantes experimentan lo que se conoce como "
            "'ganancias de novato', donde los progresos son exponenciales en los primeros 3-6 meses. "
            "Tu programa está diseñado para aprender los patrones de movimiento fundamentales, "
            "prevenir lesiones y establecer una base sólida sobre la cual construir en el futuro."
        ),
        "intermediate": (
            "\n\nCONSIDERACIONES PARA NIVEL INTERMEDIO:\n"
            "Con experiencia previa en el entrenamiento, tu programa aplica técnicas de periodización "
            "lineal y variación de estímulos para superar los plateaus que son comunes en este nivel. "
            "Se incorporan técnicas avanzadas como series descendentes, superseries y variación "
            "de rangos de repeticiones para maximizar la respuesta adaptativa."
        ),
        "advanced": (
            "\n\nCONSIDERACIONES PARA NIVEL AVANZADO:\n"
            "Como atleta avanzado, tu programa implementa periodización ondulante diaria (DUP), "
            "técnicas de intensificación como el RPE (Rate of Perceived Exertion) y bloques "
            "de acumulación-intensificación-realización. Se prioriza la recuperación y el manejo "
            "del volumen e intensidad para evitar el sobreentrenamiento."
        ),
    }
    diagnosis_parts.append(experience_texts.get(experience, experience_texts["beginner"]))

    diagnosis_text = "".join(diagnosis_parts)

    # --- Recomendaciones ---
    recommendations_list = [
        f"Consumir {target_calories} kcal diarias distribuidas en 4-5 comidas al día.",
        "Hidratarse con un mínimo de 35 ml de agua por kg de peso corporal al día.",
        "Priorizar el sueño de calidad (7-9 horas), ya que el 70% del proceso de recuperación ocurre durante el sueño.",
        "Seguir el plan de entrenamiento progresivo diseñado específicamente para tus objetivos.",
        "Registrar tu progreso semanalmente: peso, medidas y fotografías para evaluar avances objetivamente.",
        "Evitar el consumo de alcohol y alimentos ultraprocesados que sabotean el progreso.",
        "Incluir técnicas de manejo del estrés (meditación, respiración) para controlar el cortisol.",
    ]

    if primary_obj in ("fat_loss", "visceral_reduction"):
        recommendations_list.append("Realizar 20-30 minutos de caminata adicional post-cena para acelerar la oxidación de grasas.")
        recommendations_list.append("Evitar carbohidratos refinados después de las 8:00 PM.")

    if primary_obj == "muscle_gain":
        recommendations_list.append("Consumir proteína de alta calidad dentro de los 30-45 minutos post-entrenamiento.")
        recommendations_list.append("No entrenar el mismo grupo muscular con menos de 48 horas de recuperación.")

    recommendations = "\n".join(f"• {r}" for r in recommendations_list)

    # --- Tiempo estimado de resultados ---
    time_estimates = {
        "muscle_gain": "3-6 meses para cambios significativos de masa muscular (0.5-1 kg/mes en avanzados, 1-2 kg/mes en principiantes)",
        "fat_loss": "4-8 semanas para resultados visibles (0.5-1 kg de grasa por semana con el plan correcto)",
        "visceral_reduction": "6-12 semanas para reducción significativa de grasa visceral (reducción de 1-2 puntos por mes)",
        "muscle_definition": "8-16 semanas para definición muscular visible (depende del porcentaje de grasa inicial)",
        "fitness": "3-4 semanas para mejoras cardiovasculares notables; 8-12 semanas para cambios físicos visibles",
        "health": "2-4 semanas para mejoras en marcadores metabólicos; 8-12 semanas para cambios corporales",
    }
    estimated_time = time_estimates.get(primary_obj, "8-12 semanas para resultados visibles")

    # --- Estado corporal general ---
    if bmi_category == "Normal" and fat_classification in ("Atlético", "Fitness"):
        body_state = "Óptimo"
    elif bmi_category in ("Sobrepeso", "Obesidad I") or fat_classification in ("Aceptable", "Obesidad"):
        body_state = "Necesita mejora"
    elif bmi_category in ("Obesidad II", "Obesidad III"):
        body_state = "Requiere atención inmediata"
    elif bmi_category == "Bajo peso":
        body_state = "Déficit nutricional"
    else:
        body_state = "En progreso"

    # --- Áreas a mejorar ---
    areas_to_improve = []
    if fat_classification in ("Aceptable", "Obesidad"):
        areas_to_improve.append("Reducción de grasa corporal")
    if visceral_risk in ("Elevado", "Alto", "Muy alto"):
        areas_to_improve.append("Reducción de grasa visceral")
    if muscle_level in ("Bajo", "Moderado"):
        areas_to_improve.append("Incremento de masa muscular")
    if bmi_category in ("Sobrepeso", "Obesidad I", "Obesidad II", "Obesidad III"):
        areas_to_improve.append("Normalización del IMC")
    if not areas_to_improve:
        areas_to_improve.append("Mantenimiento y optimización del rendimiento")

    return {
        "diagnosis_text": diagnosis_text,
        "recommendations": recommendations,
        "estimated_time": estimated_time,
        "body_state": body_state,
        "areas_to_improve": areas_to_improve,
    }


# ---------------------------------------------------------------------------
# Función principal de análisis
# ---------------------------------------------------------------------------

def analyze_user(user: dict) -> dict:
    """
    Función principal que ejecuta el análisis completo de composición corporal
    y genera el diagnóstico integral del usuario.
    """
    weight_kg = user.get("weight_kg") or 75.0
    height_cm = user.get("height_cm") or 170.0
    age = user.get("age") or 25
    sex = user.get("sex") or "M"
    activity_level = user.get("activity_level") or "moderate"
    objectives = user.get("objectives") or "fitness"
    body_fat_pct = user.get("body_fat_pct") or 20.0
    muscle_mass = user.get("muscle_mass") or 30.0
    visceral_fat = user.get("visceral_fat") or 5

    # Cálculos principales
    bmi, bmi_category = calculate_bmi(weight_kg, height_cm)
    recommended_weight = calculate_recommended_weight(height_cm, sex)
    bmr = calculate_bmr(weight_kg, height_cm, age, sex)
    tdee = calculate_tdee(bmr, activity_level)
    calories, protein_g, carbs_g, fats_g = calculate_target_calories(tdee, objectives, weight_kg)

    # Clasificaciones
    fat_classification = classify_body_fat(body_fat_pct, sex)
    muscle_level = classify_muscle_level(muscle_mass, weight_kg, sex)
    visceral_risk = classify_visceral_risk(visceral_fat)

    # Diagnóstico
    diagnosis = generate_diagnosis(
        user_data=user,
        bmi=bmi,
        bmi_category=bmi_category,
        target_calories=calories,
        fat_classification=fat_classification,
        muscle_level=muscle_level,
        visceral_risk=visceral_risk,
    )

    return {
        "bmi": bmi,
        "bmi_category": bmi_category,
        "recommended_weight": recommended_weight,
        "body_state": diagnosis["body_state"],
        "fat_percentage": body_fat_pct,
        "fat_classification": fat_classification,
        "muscle_level": muscle_level,
        "visceral_risk": visceral_risk,
        "recommended_calories": calories,
        "protein_g": protein_g,
        "carbs_g": carbs_g,
        "fats_g": fats_g,
        "diagnosis_text": diagnosis["diagnosis_text"],
        "recommendations": diagnosis["recommendations"],
        "estimated_time": diagnosis["estimated_time"],
        "areas_to_improve": diagnosis["areas_to_improve"],
        "bmr": bmr,
        "tdee": tdee,
    }


# ---------------------------------------------------------------------------
# Q&A Fitness IA
# ---------------------------------------------------------------------------

def answer_fitness_question(question: str) -> str:
    """
    Simula una respuesta generada por IA para preguntas básicas de fitness.
    En un entorno de producción, esto se conectaría a la API de un LLM real (ej. OpenAI, Gemini).
    """
    q_lower = question.lower()
    
    if "fuerza" in q_lower or "pesas" in q_lower:
        return "El entrenamiento de fuerza es fundamental. Ayuda a aumentar la masa muscular, mejora tu metabolismo basal (quemas más calorías en reposo), fortalece tus huesos y reduce el porcentaje de grasa corporal de manera más efectiva que solo hacer cardio."
    
    elif "grasa" in q_lower or "bajar de peso" in q_lower or "adelgazar" in q_lower:
        return "Para perder grasa corporal de forma efectiva, necesitas un déficit calórico (consumir menos calorías de las que gastas). Además, es crucial mantener un alto consumo de proteína y priorizar el entrenamiento de fuerza para conservar tu masa muscular mientras pierdes grasa."
    
    elif "proteína" in q_lower or "proteina" in q_lower:
        return "La proteína es el bloque constructor de tus músculos. Consumir suficiente proteína (generalmente entre 1.6g y 2.2g por kilo de peso corporal) es esencial para la recuperación muscular, la hipertrofia y para mantener la saciedad durante un déficit calórico."
    
    elif "suplementos" in q_lower or "creatina" in q_lower or "whey" in q_lower:
        return "Los suplementos más respaldados por la ciencia son la Creatina Monohidrato (mejora fuerza y rendimiento) y la Proteína Whey (facilita alcanzar tus requerimientos diarios). Ningún suplemento es mágico; son solo complementos a una buena alimentación y entrenamiento."
    
    elif "cardio" in q_lower or "correr" in q_lower:
        return "El cardio es excelente para la salud cardiovascular y ayuda a incrementar el gasto calórico diario. Sin embargo, no debe ser tu única forma de ejercicio si buscas cambiar tu composición corporal. Se recomienda combinarlo inteligentemente con entrenamiento de fuerza."
    
    else:
        return "Como tu IA Fitness personalizada de FitPro, te recomiendo enfocarte en la constancia. La clave del éxito es mantener un plan de entrenamiento estructurado y una alimentación alineada con tus objetivos. Si tienes dudas específicas sobre tu plan, ¡estoy aquí para ayudarte!"
