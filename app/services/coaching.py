from app.schemas.coaching import CoachingContext, CoachingResponse, CoachedExercise


class CoachingOrchestrator:
    """Rules-first MVP orchestration; replace the recommendation source with an LLM later."""

    exercise_catalog: dict[str, list[str]] = {
        "dumbbell": ["dumbbell bench press", "dumbbell squat", "biceps curl"],
        "bench": ["bench press", "step-up", "seated dumbbell press"],
        "treadmill": ["walking", "easy jog", "interval jog"],
        "bodyweight": ["push-up", "bodyweight squat", "plank"],
    }

    def generate(self, context: CoachingContext) -> CoachingResponse:
        if context.heart_rate_bpm is not None and context.heart_rate_bpm >= 180:
            return CoachingResponse(
                status="stop",
                summary="Stop the session because the current heart rate requires immediate rest.",
                exercises=[],
                safety_flags=[
                    "Heart rate is at or above 180 bpm",
                    "Stop if experiencing pain, dizziness, faintness, or unusual breathlessness",
                ],
            )

        reduced = (
            context.heart_rate_bpm is not None
            and context.heart_rate_bpm >= 150
        ) or (
            context.hrv_ms is not None
            and context.hrv_ms < 25
        )

        selected_names: list[str] = []
        for equipment in context.available_equipment:
            selected_names.extend(self.exercise_catalog.get(equipment.lower(), []))
        if not selected_names:
            selected_names = self.exercise_catalog["bodyweight"]

        selected_names = list(dict.fromkeys(selected_names))[:3]
        exercise_count = min(3, context.duration_minutes // 15)
        selected_names = selected_names[:max(1, exercise_count)]

        if reduced:
            exercise_count = 1
            selected_names = selected_names[:exercise_count]

        intensity = "light" if reduced else context.planned_intensity
        set_count = 2 if intensity == "light" or context.fitness_level == "beginner" else 3
        rest_seconds = 150 if reduced else (60 if intensity != "hard" else 90)

        exercises = [
            CoachedExercise(
                name=name,
                sets=set_count,
                reps=10,
                rest_seconds=rest_seconds,
                rationale=(
                    "Selected because it matches the available equipment "
                    "and the current planned intensity."
                ),
            )
            for name in selected_names
        ]

        posture_flags = [
            f"Adjust technique: {issue}"
            for issue in context.posture_issues
            if len(context.posture_issues) <= 5
        ]

        return CoachingResponse(
            status="reduced" if reduced else "ok",
            summary=(
                "A physiologically cautious workout plan was created "
                f"for {context.goal} at {intensity} intensity."
            ),
            exercises=exercises,
            safety_flags=[
                *posture_flags,
                "Do not train through pain or dizziness",
            ],
        )

    def validate(self, response: CoachingResponse) -> bool:
        if response.status == "stop":
            return not response.exercises
        if response.status == "reduced":
            if any(exercise.sets > 3 for exercise in response.exercises):
                return False
        if any(exercise.rest_seconds < 20 for exercise in response.exercises):
            return False
        return True
