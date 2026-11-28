from enum import IntEnum
from typing import Dict, Any


class RiskLevel(IntEnum):
    NORMAL = 0
    WATCH = 1
    WARNING = 2
    HIGH_RISK = 3
    SEVERE = 4
    CRITICAL = 5


class RiskClassifier:
    """
    Classifies currency stress into 6 standardized risk levels:
    LEVEL 0: NORMAL
    LEVEL 1: WATCH (minor notable movement or spread opening)
    LEVEL 2: WARNING (depreciation or spread deserving monitoring)
    LEVEL 3: HIGH RISK (clear acceleration in currency weakening)
    LEVEL 4: SEVERE (sharp drop or rapid spread expansion)
    LEVEL 5: CRITICAL (severe crash documented by multiple sources)
    """

    @classmethod
    def classify(
        cls,
        depreciation_24h: float = 0.0,
        depreciation_7d: float = 0.0,
        depreciation_1h: float = 0.0,
        spread_percentage: float = 0.0,
        spread_expansion_24h: float = 0.0,
        is_parallel_accelerating: bool = False,
        supporting_sources: int = 1,
    ) -> RiskLevel:
        # 1. Critical Level (Level 5)
        # Drop >= 15% in 24h or >= 25% in 7d, with multiple sources
        if (depreciation_24h >= 15.0 or depreciation_7d >= 25.0) and supporting_sources >= 2:
            return RiskLevel.CRITICAL

        # 2. Severe Level (Level 4)
        # Drop >= 10% in 24h, or spread >= 50%, or spread expansion >= 10% points in 24h
        if depreciation_24h >= 10.0 or spread_percentage >= 50.0 or spread_expansion_24h >= 10.0:
            return RiskLevel.SEVERE

        # 3. High Risk Level (Level 3)
        # Drop >= 5% in 24h, or drop >= 2% in 1h, or spread >= 20%, or parallel acceleration
        if (
            depreciation_24h >= 5.0
            or depreciation_1h >= 2.0
            or spread_percentage >= 20.0
            or (is_parallel_accelerating and spread_expansion_24h >= 5.0)
        ):
            return RiskLevel.HIGH_RISK

        # 4. Warning Level (Level 2)
        # Drop >= 3% in 24h, or drop >= 1% in 1h, or spread >= 10%, or spread expansion >= 5% points
        if depreciation_24h >= 3.0 or depreciation_1h >= 1.0 or spread_percentage >= 10.0 or spread_expansion_24h >= 5.0:
            return RiskLevel.WARNING

        # 5. Watch Level (Level 1)
        # Notable change: drop >= 1.5% in 24h, or spread >= 5%
        if depreciation_24h >= 1.5 or spread_percentage >= 5.0:
            return RiskLevel.WATCH

        # 0. Normal
        return RiskLevel.NORMAL

    @classmethod
    def get_level_metadata(cls, level: RiskLevel) -> Dict[str, Any]:
        mapping = {
            RiskLevel.NORMAL: {"label_ar": "طبيعي", "label_en": "NORMAL", "color": "#10B981", "badge": "🟢"},
            RiskLevel.WATCH: {"label_ar": "مراقبة", "label_en": "WATCH", "color": "#3B82F6", "badge": "🔵"},
            RiskLevel.WARNING: {"label_ar": "تحذير", "label_en": "WARNING", "color": "#F59E0B", "badge": "⚠️"},
            RiskLevel.HIGH_RISK: {"label_ar": "عالي الخطورة", "label_en": "HIGH RISK", "color": "#F97316", "badge": "🔴"},
            RiskLevel.SEVERE: {"label_ar": "حرج وشديد", "label_en": "SEVERE", "color": "#EF4444", "badge": "🚨"},
            RiskLevel.CRITICAL: {"label_ar": "انهيار نقدي كارثي", "label_en": "CRITICAL", "color": "#7F1D1D", "badge": "💥"},
        }
        return mapping.get(level, mapping[RiskLevel.NORMAL])
