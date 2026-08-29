"""
FitPro Routine Generator
Genera rutinas de entrenamiento personalizadas de 4 semanas con progresión de cargas.
Base de datos de ejercicios con más de 70 ejercicios reales.
"""
import random
from typing import List, Dict, Any

# ---------------------------------------------------------------------------
# BASE DE DATOS DE EJERCICIOS
# ---------------------------------------------------------------------------

EXERCISE_DB: Dict[str, Dict[str, List[Dict]]] = {
    "chest": {
        "full_gym": [
            {"name": "Press de banca con barra", "muscle": "Pecho medio", "technique": "Acuéstate en el banco plano, agarra la barra con agarre prono a la anchura de los hombros. Baja la barra hasta el pecho de forma controlada y empuja hacia arriba contrayendo el pecho."},
            {"name": "Press inclinado con barra", "muscle": "Pecho superior", "technique": "Usa un banco a 30-45°. Baja la barra hacia la parte superior del pecho, evitando que los codos caigan por debajo del banco. Empuja de forma explosiva."},
            {"name": "Press declinado con barra", "muscle": "Pecho inferior", "technique": "Banco declinado a -15°. Agarra la barra más ancha que los hombros. Baja al esternón inferior y empuja controladamente."},
            {"name": "Apertura con mancuernas en plano", "muscle": "Pecho completo", "technique": "Acuéstate con mancuernas a los lados. Con codos ligeramente flexionados, abre los brazos en arco amplio hasta sentir el estiramiento, luego contrae el pecho para volver."},
            {"name": "Press inclinado con mancuernas", "muscle": "Pecho superior", "technique": "Banco a 30°. Lleva las mancuernas hasta los lados del pecho y presiona hacia arriba. Al subir, gira ligeramente las manos hacia adentro."},
            {"name": "Cable crossover alto", "muscle": "Pecho inferior-interno", "technique": "Poleas a altura alta. Párate en el centro, tira hacia abajo y al frente cruzando las manos. Contrae el pecho al final del recorrido."},
            {"name": "Fondos en paralelas", "muscle": "Pecho inferior y Tríceps", "technique": "Agárrate de las paralelas, inclínate ligeramente al frente. Baja hasta que los codos estén a 90°, empuja con fuerza. Inclínate más para enfatizar pecho."},
        ],
        "basic_gym": [
            {"name": "Press de banca con mancuernas", "muscle": "Pecho medio", "technique": "Banco plano. Lleva las mancuernas a los lados del pecho y presiona hacia arriba contrayendo el pecho en la parte superior."},
            {"name": "Press inclinado con mancuernas", "muscle": "Pecho superior", "technique": "Banco a 30-45°. Sube las mancuernas en trayectoria ligeramente convergente, girando las muñecas al llegar arriba."},
            {"name": "Apertura inclinada con mancuernas", "muscle": "Pecho superior", "technique": "Banco inclinado. Baja las mancuernas lateralmente con codos semiflexionados, siente el estiramiento y contrae para volver."},
            {"name": "Fondos entre bancos", "muscle": "Pecho inferior", "technique": "Manos en un banco atrás, pies en otro banco. Baja flexionando los codos y sube con fuerza. Para más dificultad, añade peso en el regazo."},
            {"name": "Flexiones diamante", "muscle": "Pecho interno y Tríceps", "technique": "Manos juntas formando un triángulo. Baja el pecho casi hasta las manos y empuja explosivamente. Mantén el core activo."},
        ],
        "home": [
            {"name": "Flexiones estándar", "muscle": "Pecho completo", "technique": "Manos a la anchura de los hombros, cuerpo alineado. Baja el pecho hacia el suelo y empuja. Mantén los glúteos y abdomen contraídos durante todo el movimiento."},
            {"name": "Flexiones con pies elevados", "muscle": "Pecho superior", "technique": "Pies sobre una silla o sofá. Las manos en el suelo. Baja la cabeza hacia el suelo para activar más el pecho superior."},
            {"name": "Flexiones declinadas", "muscle": "Pecho inferior", "technique": "Manos elevadas en una silla o banco. El cuerpo en ángulo descendente. Baja y sube controladamente, enfocando en el pecho inferior."},
            {"name": "Flexiones archer", "muscle": "Pecho unilateral", "technique": "Posición amplia de manos. Al bajar, desplaza el peso a un lado extendiendo el otro brazo. Alterna lados. Excelente para fuerza unilateral."},
            {"name": "Flexiones explosivas", "muscle": "Pecho-potencia", "technique": "Desde posición de flexión, empuja con tanta fuerza que las manos despeguen del suelo. Aterriza suavemente con codos semiflexionados."},
        ],
    },
    "back": {
        "full_gym": [
            {"name": "Peso muerto convencional", "muscle": "Espalda baja y completa", "technique": "Pies a la anchura de caderas, barra sobre el mediopié. Agarre doble prono o mixto. Mantén la espalda neutra al tirar. La barra sigue el cuerpo en todo momento."},
            {"name": "Jalón al pecho en polea", "muscle": "Dorsal ancho", "technique": "Agarre prono ancho. Tira la barra hacia el esternón superior mientras arqueas ligeramente la espalda. Contrae los dorsales al final del recorrido."},
            {"name": "Remo con barra", "muscle": "Dorsal y romboides", "technique": "Inclinado a 45°, espalda neutra. Tira la barra hacia el abdomen, sacando los codos hacia los lados. Aprieta los omóplatos al final."},
            {"name": "Remo en polea baja", "muscle": "Dorsal y romboides", "technique": "Sentado en la máquina. Tira el mango hacia el abdomen manteniendo el pecho abierto. No redondees la espalda baja."},
            {"name": "Pullover con mancuerna", "muscle": "Dorsal y serrato", "technique": "Tumbado transversalmente en el banco, baja la mancuerna en arco por detrás de la cabeza. Regresa contrayendo el dorsal. Mantén codos ligeramente flexionados."},
            {"name": "Remo con mancuerna un brazo", "muscle": "Dorsal unilateral", "technique": "Rodilla y mano del mismo lado en el banco. Tira la mancuerna hacia la cadera, codo pegado al cuerpo. Contrae el dorsal en la parte superior."},
            {"name": "Face pull en polea", "muscle": "Deltoides posterior y trapecio", "technique": "Polea a altura de los ojos. Tira hacia la cara abriendo los codos hacia los lados. Rotación externa de hombros al final. Fundamental para salud de hombros."},
        ],
        "basic_gym": [
            {"name": "Jalón con mancuernas inclinado", "muscle": "Dorsal", "technique": "Tumbado boca abajo en banco inclinado. Tira las mancuernas hacia los costados como remo simultáneo. Aprieta los omóplatos."},
            {"name": "Remo con mancuernas", "muscle": "Dorsal y romboides", "technique": "Párate con espalda neutra inclinada. Tira ambas mancuernas hacia el abdomen simultáneamente. Contrae la espalda media."},
            {"name": "Buenos días con mancuernas", "muscle": "Espalda baja y cadena posterior", "technique": "Mancuernas en los hombros, pies a la anchura de caderas. Bisagra de cadera hacia adelante manteniendo espalda neutra. Regresa apretando glúteos."},
            {"name": "Remo un brazo con mancuerna", "muscle": "Dorsal unilateral", "technique": "Mano y rodilla en banco. Tira la mancuerna hacia la cadera. Pausa de 1 segundo arriba para maximizar la contracción."},
            {"name": "Superman", "muscle": "Espalda baja y glúteos", "technique": "Boca abajo en el suelo. Levanta simultáneamente brazos, pecho y piernas. Mantén 2-3 segundos arriba. Activa toda la cadena posterior."},
        ],
        "home": [
            {"name": "Dominadas", "muscle": "Dorsal ancho", "technique": "Agarre prono, manos más anchas que los hombros. Tira del cuerpo hasta que la barbilla supere la barra. Baja de forma controlada."},
            {"name": "Remo invertido en mesa", "muscle": "Dorsal y bíceps", "technique": "Tumbado bajo la mesa, agarra el borde. Tira del pecho hacia la mesa manteniendo el cuerpo rígido. Excelente alternativa a las dominadas."},
            {"name": "Extensiones de espalda en el suelo", "muscle": "Erectors y glúteos", "technique": "Boca abajo. Levanta el pecho del suelo usando solo los músculos de la espalda. Mantén el cuello neutro. Pausa 2s arriba."},
            {"name": "Dominadas supinas", "muscle": "Dorsal y bíceps", "technique": "Agarre supino (palmas hacia ti), manos a la anchura de los hombros. Tira con fuerza. Este agarre activa más el bíceps."},
            {"name": "Bird dog", "muscle": "Core y estabilizadores de espalda", "technique": "A cuatro patas. Extiende simultáneamente brazo izquierdo y pierna derecha. Mantén la cadera nivelada. Alterna lados. Perfecto para estabilización lumbar."},
        ],
    },
    "legs": {
        "full_gym": [
            {"name": "Sentadilla con barra (back squat)", "muscle": "Cuádriceps, glúteos, isquios", "technique": "Barra en trapecios. Pies a la anchura de hombros, puntas ligeramente abiertas. Baja como si te fueras a sentar, rodillas siguiendo la dirección de los pies. Sube explosivamente."},
            {"name": "Prensa de piernas 45°", "muscle": "Cuádriceps y glúteos", "technique": "Pies a la anchura de caderas en la plataforma. Baja hasta 90° de rodillas. Empuja con los talones, no bloquees las rodillas al extender."},
            {"name": "Extensión de cuádriceps en máquina", "muscle": "Cuádriceps (aislamiento)", "technique": "Ajusta el respaldo para que la articulación de la rodilla quede alineada con el eje de la máquina. Extiende completamente y baja controlando la fase excéntrica."},
            {"name": "Curl femoral tumbado", "muscle": "Isquiotibiales (aislamiento)", "technique": "Tumbado boca abajo. Dobla las rodillas llevando los talones hacia los glúteos. Baja lentamente (3 segundos excéntrico)."},
            {"name": "Hip thrust con barra", "muscle": "Glúteos máximo", "technique": "Espalda en banco, barra sobre las caderas con almohadilla. Empuja las caderas hacia arriba hasta que el cuerpo forme una línea recta. Aprieta glúteos arriba."},
            {"name": "Peso muerto rumano", "muscle": "Isquios y glúteos", "technique": "Barra o mancuernas. Bisagra de cadera deslizando la barra por los muslos. Mantén la espalda neutra. Baja hasta sentir estiramiento en isquios."},
            {"name": "Sentadilla sumo", "muscle": "Aductores, glúteos y cuádriceps", "technique": "Pies más anchos que los hombros, puntas muy abiertas. Baja con la espalda recta. Activa los aductores al subir."},
        ],
        "basic_gym": [
            {"name": "Sentadilla con mancuernas goblet", "muscle": "Cuádriceps y glúteos", "technique": "Sostén una mancuerna verticalmente frente al pecho. Pies a la anchura de hombros. Sentadilla profunda manteniendo el talón en el suelo. El peso ayuda a mantener el torso erguido."},
            {"name": "Zancada con mancuernas", "muscle": "Cuádriceps y glúteos", "technique": "Da un paso largo al frente. Baja la rodilla trasera casi al suelo. Empuja con el talón delantero para volver. Mantén el torso vertical."},
            {"name": "Peso muerto rumano con mancuernas", "muscle": "Isquios y glúteos", "technique": "Mancuernas frente a los muslos. Bisagra de cadera manteniendo espalda neutra. Baja hasta la mitad de la tibia. Aprieta glúteos al subir."},
            {"name": "Hip thrust con mancuerna", "muscle": "Glúteos", "technique": "Espalda en banco, mancuerna sobre caderas. Empuja hacia arriba. Mantén 1 segundo en la contracción máxima. Baja controlado."},
            {"name": "Sentadilla búlgara con mancuernas", "muscle": "Cuádriceps unilateral y glúteos", "technique": "Pie trasero elevado en banco, pie delantero adelantado. Baja verticalmente. Excelente para corregir desequilibrios entre piernas."},
        ],
        "home": [
            {"name": "Sentadilla con peso corporal", "muscle": "Cuádriceps y glúteos", "technique": "Pies a la anchura de hombros. Baja controladamente hasta los 90°. Sube empujando los talones. Para progresar, agrega pausas abajo o salta al subir."},
            {"name": "Zancada estática", "muscle": "Cuádriceps y glúteos", "technique": "Posición de zancada. Baja la rodilla trasera casi al suelo. Sube. Completa todas las reps de un lado antes de cambiar."},
            {"name": "Puente de glúteos", "muscle": "Glúteos e isquios", "technique": "Tumbado boca arriba, rodillas flexionadas. Empuja las caderas hacia arriba apretando glúteos. Para aumentar la dificultad, haz una pierna a la vez."},
            {"name": "Sentadilla a una pierna (pistol)", "muscle": "Cuádriceps unilateral", "technique": "De pie sobre una pierna. Baja en sentadilla profunda extendiendo la otra pierna al frente. Usa una silla de apoyo si es necesario al inicio."},
            {"name": "Saltos al cajón (step up explosivo)", "muscle": "Piernas completo y cardio", "technique": "Desde el suelo, salta sobre un step, escalón o cajón estable. Aterriza suavemente con ambos pies. Baja y repite. Excelente para potencia y quema calórica."},
        ],
    },
    "shoulders": {
        "full_gym": [
            {"name": "Press militar con barra", "muscle": "Deltoides anterior y medio", "technique": "De pie o sentado. Barra al frente del cuello, agarre prono. Empuja hacia arriba hasta extender los brazos. Baja controlado. Mantén el core activo."},
            {"name": "Press Arnold con mancuernas", "muscle": "Deltoides completo", "technique": "Mancuernas frente a los hombros, palmas hacia ti. Al presionar, gira las muñecas hacia afuera. Al bajar, el movimiento inverso. Activa los 3 haces del deltoides."},
            {"name": "Elevaciones laterales con mancuernas", "muscle": "Deltoides medio", "technique": "De pie. Mancuernas a los costados. Eleva lateralmente hasta la altura de los hombros con codos ligeramente flexionados. Pulgares ligeramente abajo en la parte superior."},
            {"name": "Elevaciones frontales con barra", "muscle": "Deltoides anterior", "technique": "Barra con agarre prono. Eleva al frente hasta la altura de los hombros. Evita balancear el cuerpo. Baja controladamente."},
            {"name": "Pájaros con mancuernas", "muscle": "Deltoides posterior", "technique": "Inclinado a 45°. Eleva las mancuernas lateralmente con codos ligeramente flexionados. Aprieta el deltoides posterior en la parte superior."},
            {"name": "Press en máquina de hombros", "muscle": "Deltoides anterior y medio", "technique": "Ajusta el asiento para que los mangos queden a la altura de los hombros. Presiona hacia arriba sin bloquear los codos completamente."},
        ],
        "basic_gym": [
            {"name": "Press con mancuernas sentado", "muscle": "Deltoides anterior y medio", "technique": "Sentado en banco con respaldo. Mancuernas a la altura de los hombros. Presiona hacia arriba convergiendo ligeramente. Baja controlado."},
            {"name": "Elevaciones laterales sentado", "muscle": "Deltoides medio", "technique": "Sentado elimina el impulso de las piernas. Eleva con control, sin balancear. Para progresar, añade pausa de 1s arriba."},
            {"name": "Pájaros inclinados", "muscle": "Deltoides posterior", "technique": "Inclinado en banco a 45°. Eleva las mancuernas lateralmente. El deltoides posterior es frecuentemente olvidado y vital para la salud del hombro."},
            {"name": "Encogimientos de hombros con mancuernas", "muscle": "Trapecio", "technique": "Mancuernas a los costados. Eleva los hombros hacia las orejas. Mantén 1 segundo arriba. Baja completamente. No gires el cuello."},
            {"name": "W-raises con mancuernas", "muscle": "Rotadores externos y posterior", "technique": "Inclinado, codos a 90°. Rota los brazos externamente formando una W. Fundamental para corregir la postura y proteger el manguito rotador."},
        ],
        "home": [
            {"name": "Flexiones de pica", "muscle": "Deltoides anterior y medio", "technique": "Desde posición de perro mirando abajo, dobla los codos llevando la cabeza hacia el suelo. Empuja volviendo. Las caderas permanecen altas durante todo el movimiento."},
            {"name": "Elevaciones laterales con botellas", "muscle": "Deltoides medio", "technique": "Usa botellas de agua o cualquier objeto de peso similar. Misma técnica que con mancuernas. La constancia es más importante que el peso."},
            {"name": "Press con mochila", "muscle": "Deltoides completo", "technique": "Coloca peso en una mochila. Sostén la mochila frente al pecho y realiza el movimiento de press militar. Aumenta el peso gradualmente."},
            {"name": "Plancha lateral con rotación", "muscle": "Core y estabilizadores de hombro", "technique": "Desde plancha lateral, extiende el brazo libre hacia el techo. Rota el torso hacia abajo pasando el brazo por debajo. Excelente para estabilidad escapular."},
            {"name": "Handstand push-ups (contra la pared)", "muscle": "Deltoides y tríceps avanzado", "technique": "Parado de manos con talones en la pared. Dobla los codos bajando la cabeza hacia el suelo. Empuja volviendo. Solo para niveles intermedios/avanzados."},
        ],
    },
    "arms": {
        "full_gym": [
            {"name": "Curl con barra EZ", "muscle": "Bíceps", "technique": "Agarre supino en barra EZ. Fija los codos a los costados. Curla hacia los hombros. Baja lentamente (fase excéntrica de 3 segundos). No balances la espalda."},
            {"name": "Curl martillo con mancuernas", "muscle": "Bíceps y braquial", "technique": "Mancuernas con agarre neutro (martillo). Curla manteniendo los pulgares hacia arriba. Activa más el braquial y el braquiorradial."},
            {"name": "Curl en polea baja", "muscle": "Bíceps (tensión constante)", "technique": "Polea baja. La polea mantiene tensión durante todo el recorrido. Ideal para completar el entrenamiento de bíceps."},
            {"name": "Extensión de tríceps en polea alta (press down)", "muscle": "Tríceps completo", "technique": "Agarre prono en barra recta o V. Fija los codos. Extiende hacia abajo hasta bloquear los codos. Aprieta el tríceps al final."},
            {"name": "Press francés con barra EZ", "muscle": "Tríceps (cabeza larga)", "technique": "Tumbado en banco. Baja la barra hacia la frente o la parte trasera de la cabeza. Extiende. Los codos apuntan al techo en todo momento."},
            {"name": "Extensión de tríceps sobre la cabeza con mancuerna", "muscle": "Tríceps (cabeza larga)", "technique": "Mancuerna sobre la cabeza con ambas manos. Baja por detrás de la cabeza. Extiende. La cabeza larga solo se activa completamente con el brazo elevado."},
        ],
        "basic_gym": [
            {"name": "Curl con mancuernas alternado", "muscle": "Bíceps", "technique": "De pie o sentado. Alterna brazos. Mantén el codo fijo. Rota ligeramente la muñeca hacia afuera al subir para maximizar la contracción."},
            {"name": "Curl concentrado", "muscle": "Bíceps (pico)", "technique": "Sentado, codo interno del muslo. Curla la mancuerna hacia el hombro. Pausa de 1 segundo arriba. Baja controlado. Excelente para el pico del bíceps."},
            {"name": "Extensión de tríceps con mancuerna un brazo", "muscle": "Tríceps", "technique": "Sentado. Mancuerna sobre la cabeza con un brazo. Baja por detrás de la cabeza. Extiende. Otro brazo puede asistir el codo."},
            {"name": "Kickbacks de tríceps con mancuerna", "muscle": "Tríceps", "technique": "Inclinado con apoyo. Brazo paralelo al suelo. Extiende hacia atrás hasta bloquear el codo. Contrae el tríceps. Baja controlado."},
            {"name": "Curl de muñeca (wrist curl)", "muscle": "Antebrazos y flexores", "technique": "Sentado, antebrazo en el muslo. Mancuerna o barra. Dobla la muñeca hacia ti. Importante para la fuerza de agarre."},
        ],
        "home": [
            {"name": "Curl con toalla o banda elástica", "muscle": "Bíceps", "technique": "Pisa una toalla o banda elástica. Curla con ambas manos. La toalla ofrece resistencia progresiva. Para aumentar la dificultad usa mayor tensión."},
            {"name": "Fondos en silla (dips)", "muscle": "Tríceps", "technique": "Manos en el borde de una silla estable. Pies extendidos al frente. Baja flexionando los codos hasta 90°. Empuja volviendo. Para más dificultad, eleva los pies."},
            {"name": "Extensión de tríceps en el suelo", "muscle": "Tríceps", "technique": "Boca arriba, manos cerca de los hombros apuntando hacia los pies. Dobla y extiende los codos manteniendo los brazos verticales."},
            {"name": "Curl de bíceps isométrico en pared", "muscle": "Bíceps", "technique": "Coloca la mano bajo el borde de una mesa resistente. Tira hacia arriba con fuerza isométrica durante 10 segundos. Alterna brazos."},
            {"name": "Flexiones con agarre cerrado", "muscle": "Tríceps y pecho interno", "technique": "Manos juntas bajo el esternón. Al bajar, los codos van hacia atrás a los costados del cuerpo. Excelente para tríceps sin equipo."},
        ],
    },
    "core": {
        "full_gym": [
            {"name": "Crunch en polea alta", "muscle": "Abdomen superior", "technique": "De rodillas frente a la polea alta. Agarra la cuerda por los lados de la cabeza. Curva el torso hacia abajo contrayendo el abdomen. No bajes con las caderas."},
            {"name": "Rueda abdominal (ab wheel)", "muscle": "Core completo", "technique": "De rodillas con la rueda. Extiende hacia adelante manteniendo el core activo. Regresa usando el abdomen, no la espalda. Avanzado: desde los pies."},
            {"name": "Plancha frontal", "muscle": "Core completo y estabilización", "technique": "En antebrazos y punta de pies. Cuerpo recto como una tabla. No eleves las caderas ni las dejes caer. Respira normalmente. Incrementa el tiempo progresivamente."},
            {"name": "Russian twist con disco o medicine ball", "muscle": "Oblicuos", "technique": "Sentado a 45°, pies elevados o en el suelo. Gira el torso de lado a lado con control. Para más intensidad, eleva los pies del suelo."},
            {"name": "Leg raises colgado en barra", "muscle": "Abdomen inferior y flexores de cadera", "technique": "Colgado de la barra. Eleva las piernas hasta los 90° o más. Evita balancearte. Para principiantes: dobla las rodillas."},
        ],
        "basic_gym": [
            {"name": "Crunch con mancuerna", "muscle": "Abdomen superior", "technique": "Tumbado. Mancuerna sobre el pecho. Curva el torso levantando los omóplatos. Contrae el abdomen. El cuello neutro, no halones de la cabeza."},
            {"name": "Plancha lateral", "muscle": "Oblicuos y core lateral", "technique": "Apoyado en un antebrazo y el borde del pie. Cuerpo recto. Para incrementar la dificultad, eleva la cadera o añade rotación del brazo libre."},
            {"name": "Elevación de piernas en banco", "muscle": "Abdomen inferior", "technique": "Sentado al borde de un banco, manos a los lados. Eleva las rodillas hacia el pecho. Baja controlado sin que los pies toquen el suelo."},
            {"name": "Bicicleta abdominal", "muscle": "Oblicuos y abdomen completo", "technique": "Tumbado. Lleva codo derecho a la rodilla izquierda alternando. Mantén las manos detrás de la cabeza sin jalar el cuello."},
            {"name": "Dead bug", "muscle": "Core profundo (transverso)", "technique": "Tumbado boca arriba. Brazos y piernas elevados. Extiende simultáneamente brazo derecho y pierna izquierda. Mantén la espalda baja pegada al suelo."},
        ],
        "home": [
            {"name": "Plancha frontal", "muscle": "Core completo", "technique": "En antebrazos y puntas de pies. Cuerpo en línea recta. Activa el abdomen, los glúteos y los cuádriceps. Respira de forma controlada."},
            {"name": "Crunch con twist", "muscle": "Abdomen y oblicuos", "technique": "Tumbado. Al subir en el crunch, gira hacia un lado. Alterna lados. Combina el trabajo del recto abdominal y los oblicuos en un solo movimiento."},
            {"name": "Mountain climbers", "muscle": "Core y cardio", "technique": "Posición de plancha alta. Alterna llevando las rodillas al pecho de forma rápida. Mantén las caderas bajas y el core activo. Excelente para quemar grasa."},
            {"name": "V-ups", "muscle": "Abdomen completo", "technique": "Tumbado. Eleva simultáneamente piernas y torso formando una V. Toca los pies con las manos. Baja controlado. Uno de los mejores ejercicios de abdomen."},
            {"name": "Hollow body hold", "muscle": "Core y estabilización profunda", "technique": "Tumbado. Eleva ligeramente los hombros y las piernas del suelo. Brazos extendidos sobre la cabeza. Mantén la posición. Esencial en gimnasia y calistenia."},
        ],
    },
    "cardio": {
        "full_gym": [
            {"name": "HIIT en cinta de correr", "muscle": "Cardiovascular y piernas", "technique": "Alterna 30 segundos de sprint al máximo esfuerzo con 90 segundos de caminata. Realiza 8-10 rondas. Precalienta 5 minutos. Enfriamiento 5 minutos."},
            {"name": "Escaladora (Stairmaster)", "muscle": "Glúteos, cuádriceps y cardiovascular", "technique": "Intensidad moderada-alta durante 20-30 minutos. La escaladora combina trabajo muscular con quema calórica. Ideal para grasa visceral."},
            {"name": "Remo en máquina (ergómetro)", "muscle": "Cuerpo completo y cardiovascular", "technique": "Tira con las piernas primero, luego inclina el torso atrás y finalmente tira con los brazos. Regresa en orden inverso. Potente quemador calórico."},
            {"name": "Bicicleta estacionaria HIIT", "muscle": "Piernas y cardiovascular", "technique": "2 minutos al 60% RPE, 30 segundos al 100% RPE. Repite 10-12 veces. El ciclismo en intervalos es altamente efectivo para la pérdida de grasa visceral."},
            {"name": "Battle ropes", "muscle": "Cuerpo completo y potencia", "technique": "Ondas alternas o simultáneas con las cuerdas. 30 segundos de trabajo máximo, 30 segundos de descanso. 10 rondas. Quema enorme de calorías."},
        ],
        "basic_gym": [
            {"name": "Saltar la cuerda", "muscle": "Cardiovascular y coordinación", "technique": "Salta a ritmo constante durante 30-60 segundos. Descansa 30 segundos. Repite 10 veces. La cuerda es una herramienta muy subestimada para el cardio."},
            {"name": "Burpees", "muscle": "Cuerpo completo y cardiovascular", "technique": "De pie, baja al suelo en posición de flexión, haz una flexión (opcional), salta hacia adelante y salta con los brazos en alto. Encadena repeticiones sin pausa."},
            {"name": "Jumping jacks", "muscle": "Cardiovascular y movilidad", "technique": "Salta abriendo piernas y brazos simultáneamente. Vuelve. Realiza a ritmo rápido durante 45 segundos como parte del circuito de calentamiento o HIIT."},
            {"name": "Box jumps", "muscle": "Piernas, potencia y cardiovascular", "technique": "Frente a un cajón o step. Salta con ambos pies aterrizando suavemente sobre la plataforma. Baja controladamente. Desarrolla potencia explosiva."},
            {"name": "Caminata inclinada (treadmill walk)", "muscle": "Glúteos y cardiovascular LISS", "technique": "Cinta a 6-8% de inclinación, velocidad 5-6 km/h. 30-45 minutos. El LISS (Low Intensity Steady State) es altamente efectivo para la oxidación de grasa."},
        ],
        "home": [
            {"name": "Carrera en el lugar de alta rodilla", "muscle": "Cardiovascular y cuádriceps", "technique": "Corre en el lugar elevando las rodillas hasta la altura de la cadera. Brazos en movimiento coordinado. 30 segundos de trabajo, 15 de descanso. Repite 10 veces."},
            {"name": "Burpees en casa", "muscle": "Cuerpo completo y cardiovascular", "technique": "El ejercicio más completo sin equipo. Haz la versión completa con flexión o la versión simplificada. Progresa gradualmente."},
            {"name": "Saltos de tijera (Jumping Jacks)", "muscle": "Cardiovascular y coordinación", "technique": "Ideal como calentamiento o dentro de un HIIT casero. Coordina el movimiento de brazos y piernas. Aumenta la velocidad progresivamente."},
            {"name": "Sentadillas con salto", "muscle": "Piernas, glúteos y potencia", "technique": "Baja en sentadilla y al subir explota hacia arriba saltando. Aterriza suavemente con rodillas semiflexionadas. Excelente para quemar calorías."},
            {"name": "Shadow boxing", "muscle": "Cardiovascular y coordinación", "technique": "Boxea en el aire combinando jabs, ganchos y upper cuts con movimiento de pies. 3 minutos de rounds con 1 minuto de descanso. Desarrolla coordinación y resistencia."},
        ],
    },
}

# ---------------------------------------------------------------------------
# PLANTILLAS DE SPLIT
# ---------------------------------------------------------------------------

SPLIT_TEMPLATES = {
    3: [
        {"name": "Push – Pecho/Hombros/Tríceps", "groups": ["chest", "shoulders", "arms"]},
        {"name": "Pull – Espalda/Bíceps", "groups": ["back", "arms"]},
        {"name": "Legs – Piernas/Core", "groups": ["legs", "core"]},
    ],
    4: [
        {"name": "Pecho y Tríceps", "groups": ["chest", "arms"]},
        {"name": "Espalda y Bíceps", "groups": ["back", "arms"]},
        {"name": "Piernas", "groups": ["legs", "core"]},
        {"name": "Hombros y Core", "groups": ["shoulders", "core"]},
    ],
    5: [
        {"name": "Pecho", "groups": ["chest"]},
        {"name": "Espalda", "groups": ["back"]},
        {"name": "Piernas", "groups": ["legs"]},
        {"name": "Hombros", "groups": ["shoulders"]},
        {"name": "Brazos y Core", "groups": ["arms", "core"]},
    ],
    6: [
        {"name": "Pecho", "groups": ["chest"]},
        {"name": "Espalda", "groups": ["back"]},
        {"name": "Piernas", "groups": ["legs"]},
        {"name": "Hombros", "groups": ["shoulders"]},
        {"name": "Brazos", "groups": ["arms"]},
        {"name": "Core y Cardio", "groups": ["core", "cardio"]},
    ],
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_sets_reps(experience: str, objective: str, week: int = 1) -> dict:
    """
    Determina sets, reps y descanso según la experiencia, objetivo y semana
    para implementar sobrecarga progresiva.
    """
    base = {
        "beginner": {"sets": 3, "reps": "12-15", "rest_seconds": 60},
        "intermediate": {"sets": 4, "reps": "8-12", "rest_seconds": 75},
        "advanced": {"sets": 5, "reps": "5-8", "rest_seconds": 90},
    }.get(experience, {"sets": 3, "reps": "12-15", "rest_seconds": 60})

    # Ajustar por objetivo
    if objective in ("fat_loss", "visceral_reduction", "fitness"):
        base["rest_seconds"] = max(45, base["rest_seconds"] - 15)
    elif objective == "muscle_gain":
        base["rest_seconds"] = min(120, base["rest_seconds"] + 15)

    # Progresión semanal (sobrecarga progresiva)
    week_adjustments = {
        1: {"sets_add": 0, "note": "Semana de adaptación – aprende la técnica"},
        2: {"sets_add": 0, "note": "Semana de volumen – incrementa el peso 5%"},
        3: {"sets_add": 1, "note": "Semana de intensificación – más series"},
        4: {"sets_add": 0, "note": "Semana de descarga – reduce el peso al 70%"},
    }
    adj = week_adjustments.get(week, week_adjustments[1])
    if week == 3:
        base["sets"] = min(6, base["sets"] + adj["sets_add"])
    base["week_note"] = adj["note"]

    return base


def get_exercises_for_group(group: str, equipment: str, count: int = 3) -> List[Dict]:
    """Obtiene ejercicios de un grupo muscular para el equipo dado."""
    equipment_key = equipment if equipment in ("full_gym", "basic_gym", "home") else "basic_gym"
    exercises = EXERCISE_DB.get(group, {}).get(equipment_key, [])
    if not exercises:
        exercises = EXERCISE_DB.get(group, {}).get("basic_gym", [])
    if not exercises:
        exercises = EXERCISE_DB.get(group, {}).get("home", [])

    selected = random.sample(exercises, min(count, len(exercises)))
    return selected


def generate_day_routine(
    day_name: str,
    muscle_groups: List[str],
    equipment: str,
    experience: str,
    objective: str,
    week: int = 1,
) -> Dict[str, Any]:
    """Genera la rutina de un día de entrenamiento."""
    params = get_sets_reps(experience, objective, week)
    exercises = []

    # Agregar cardio de calentamiento si el objetivo incluye pérdida de grasa
    if objective in ("fat_loss", "visceral_reduction", "fitness"):
        cardio_warmup = {
            "name": "Cardio de calentamiento",
            "type": "warmup",
            "duration_minutes": 10,
            "intensity": "moderada",
            "description": "10 minutos en cinta, bicicleta o saltar la cuerda a intensidad moderada para activar el metabolismo.",
        }
        exercises.append(cardio_warmup)

    # Ejercicios por grupo muscular
    for group in muscle_groups:
        if group == "cardio":
            count = 2
        elif group == "core":
            count = 2
        else:
            count = 3 if len(muscle_groups) == 1 else 2

        group_exercises = get_exercises_for_group(group, equipment, count)
        for ex in group_exercises:
            exercises.append({
                "name": ex["name"],
                "muscle": ex["muscle"],
                "technique": ex["technique"],
                "sets": params["sets"],
                "reps": params["reps"],
                "rest_seconds": params["rest_seconds"],
                "group": group,
            })

    # Cardio finalizador si aplica
    if objective in ("fat_loss", "visceral_reduction") and "cardio" not in muscle_groups:
        exercises.append({
            "name": "Cardio finalizador LISS",
            "type": "finisher",
            "duration_minutes": 20,
            "intensity": "baja-moderada",
            "description": "20 minutos de cardio de baja intensidad al finalizar el entrenamiento para maximizar la oxidación de grasas.",
        })

    return {
        "day": day_name,
        "muscle_groups": muscle_groups,
        "week_note": params["week_note"],
        "exercises": exercises,
        "estimated_duration_minutes": 45 + (len(exercises) * 3),
    }


def generate_monthly_routine(user: dict) -> dict:
    """
    Genera una rutina mensual completa de 4 semanas con progresión.
    Incluye días de entrenamiento y descanso según los días disponibles del usuario.
    """
    available_days = user.get("available_days") or 4
    equipment = user.get("equipment") or "full_gym"
    experience = user.get("experience") or "beginner"
    objectives_raw = user.get("objectives") or "fitness"
    obj_list = [o.strip() for o in objectives_raw.split(",") if o.strip()]
    primary_objective = obj_list[0] if obj_list else "fitness"

    # Obtener el split correspondiente
    days_key = available_days if available_days in SPLIT_TEMPLATES else 4
    split = SPLIT_TEMPLATES[days_key]

    # Nombres de los días de la semana
    all_days = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
    rest_day_name = "Descanso Activo"

    weeks = []
    for week_num in range(1, 5):
        week_days = []
        training_day_idx = 0

        for day_name in all_days:
            if training_day_idx < len(split):
                split_day = split[training_day_idx]
                day_routine = generate_day_routine(
                    day_name=day_name,
                    muscle_groups=split_day["groups"],
                    equipment=equipment,
                    experience=experience,
                    objective=primary_objective,
                    week=week_num,
                )
                day_routine["split_name"] = split_day["name"]
                day_routine["is_rest"] = False
                week_days.append(day_routine)
                training_day_idx += 1
            else:
                week_days.append({
                    "day": day_name,
                    "is_rest": True,
                    "split_name": rest_day_name,
                    "description": (
                        "Día de descanso activo. Realiza actividades de baja intensidad como caminata, "
                        "estiramientos, yoga o natación suave. El descanso es parte fundamental del proceso "
                        "de recuperación y crecimiento muscular."
                    ),
                })

        week_progression = {
            1: "Semana de Adaptación: Enfócate en aprender la técnica correcta con pesos moderados.",
            2: "Semana de Volumen: Incrementa el peso en un 5-7% respecto a la semana anterior.",
            3: "Semana de Intensificación: Añade una serie extra por ejercicio principal.",
            4: "Semana de Descarga (Deload): Reduce el peso al 60-70% para recuperación y supercompensación.",
        }

        weeks.append({
            "week": week_num,
            "week_name": f"Semana {week_num}",
            "progression_note": week_progression[week_num],
            "days": week_days,
        })

    return {
        "split_type": f"{available_days} días por semana",
        "objective": primary_objective,
        "experience_level": experience,
        "equipment": equipment,
        "general_notes": (
            "NOTAS GENERALES:\n"
            "• Siempre realiza 5-10 minutos de calentamiento dinámico antes de comenzar.\n"
            "• Termina con 5-10 minutos de enfriamiento y estiramientos estáticos.\n"
            "• Si no llegas al peso o las repeticiones indicadas, no hay problema — la consistencia supera a la perfección.\n"
            "• Hidratación: bebe agua antes, durante y después del entrenamiento.\n"
            "• Si sientes dolor agudo (no solo molestia muscular), detente y consulta a tu entrenador."
        ),
        "weeks": weeks,
    }
