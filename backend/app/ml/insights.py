"""Health Insights Generation ML Module.

This module analyzes historical health data to generate trends and insights.
IMPORTANT: This is a demonstration implementation. Results are for informational purposes only.
"""
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from collections import defaultdict
import numpy as np
import pandas as pd
from scipy import stats

logger = logging.getLogger(__name__)


@dataclass
class VitalSignsPoint:
    """Single vital signs measurement."""
    timestamp: datetime
    temperature_celsius: Optional[float] = None
    heart_rate_bpm: Optional[int] = None
    respiratory_rate_bpm: Optional[int] = None
    systolic_bp_mmhg: Optional[int] = None
    diastolic_bp_mmhg: Optional[int] = None
    oxygen_saturation_pct: Optional[float] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    bmi: Optional[float] = None
    pain_scale: Optional[int] = None
    glasgow_coma_scale: Optional[int] = None


@dataclass
class TrendAnalysis:
    """Trend analysis result for a vital sign."""
    metric: str
    trend_direction: str  # 'increasing', 'decreasing', 'stable'
    trend_strength: float  # 0-1
    slope: float  # Change per day
    r_squared: float
    current_value: float
    previous_value: Optional[float]
    change_percent: Optional[float]
    is_significant: bool
    p_value: float


@dataclass
class AnomalyDetection:
    """Anomaly detection result."""
    metric: str
    timestamp: datetime
    value: float
    expected_range: Tuple[float, float]
    severity: str  # 'mild', 'moderate', 'severe'
    description: str


@dataclass
class HealthInsight:
    """Generated health insight."""
    insight_type: str  # 'trend', 'anomaly', 'correlation', 'milestone', 'reminder'
    title: str
    description: str
    severity: str  # 'info', 'warning', 'alert'
    metrics_involved: List[str]
    time_period: str
    confidence: float
    actionable: bool
    recommended_action: Optional[str] = None
    generated_at: datetime = None

    def __post_init__(self):
        if self.generated_at is None:
            self.generated_at = datetime.now(timezone.utc)


class HealthInsightsGenerator:
    """Generates health insights from historical vital signs data."""

    # Normal ranges for vital signs (min, max)
    NORMAL_RANGES = {
        "temperature_celsius": (36.1, 37.2),
        "heart_rate_bpm": (60, 100),
        "respiratory_rate_bpm": (12, 20),
        "systolic_bp_mmhg": (90, 120),
        "diastolic_bp_mmhg": (60, 80),
        "oxygen_saturation_pct": (95, 100),
        "weight_kg": None,  # Highly individual
        "bmi": (18.5, 24.9),
        "pain_scale": (0, 3),  # Normal is low pain
    }

    # Minimum data points needed for trend analysis
    MIN_POINTS_FOR_TREND = 5

    def __init__(self):
        self.insights_cache = {}

    def analyze_vitals_history(
        self,
        vitals_data: List[VitalSignsPoint],
        time_window_days: int = 90
    ) -> Dict[str, Any]:
        """Analyze vital signs history and generate insights.

        Args:
            vitals_data: List of vital signs measurements
            time_window_days: Time window for analysis

        Returns:
            Dictionary with trends, anomalies, and insights
        """
        if not vitals_data:
            return {
                "trends": [],
                "anomalies": [],
                "insights": [],
                "summary": "No data available for analysis",
            }

        # Filter to time window
        cutoff = datetime.now(timezone.utc) - timedelta(days=time_window_days)
        recent_vitals = [v for v in vitals_data if v.timestamp >= cutoff]

        if len(recent_vitals) < self.MIN_POINTS_FOR_TREND:
            return {
                "trends": [],
                "anomalies": [],
                "insights": [HealthInsight(
                    insight_type="info",
                    title="Insufficient Data",
                    description=f"Need at least {self.MIN_POINTS_FOR_TREND} data points for trend analysis. Currently have {len(recent_vitals)}.",
                    severity="info",
                    metrics_involved=[],
                    time_period=f"{time_window_days} days",
                    confidence=1.0,
                    actionable=False,
                )],
                "summary": "Insufficient data for analysis",
            }

        # Convert to DataFrame for analysis
        df = self._vitals_to_dataframe(recent_vitals)

        # Analyze trends for each metric
        trends = self._analyze_trends(df)

        # Detect anomalies
        anomalies = self._detect_anomalies(df)

        # Generate insights
        insights = self._generate_insights(trends, anomalies, df)

        # Create summary
        summary = self._create_summary(trends, anomalies, insights)

        return {
            "trends": [t.__dict__ for t in trends],
            "anomalies": [a.__dict__ for a in anomalies],
            "insights": [i.__dict__ for i in insights],
            "summary": summary,
            "data_points": len(recent_vitals),
            "time_window_days": time_window_days,
            "analyzed_at": datetime.now(timezone.utc).isoformat(),
        }

    def _vitals_to_dataframe(self, vitals: List[VitalSignsPoint]) -> pd.DataFrame:
        """Convert vital signs to DataFrame."""
        rows = []
        for v in vitals:
            row = {"timestamp": v.timestamp}
            for field in [
                "temperature_celsius", "heart_rate_bpm", "respiratory_rate_bpm",
                "systolic_bp_mmhg", "diastolic_bp_mmhg", "oxygen_saturation_pct",
                "weight_kg", "height_cm", "bmi", "pain_scale", "glasgow_coma_scale"
            ]:
                row[field] = getattr(v, field)
            rows.append(row)

        df = pd.DataFrame(rows)
        df = df.sort_values("timestamp")
        df = df.set_index("timestamp")
        return df

    def _analyze_trends(self, df: pd.DataFrame) -> List[TrendAnalysis]:
        """Analyze trends for each metric."""
        trends = []

        for metric in self.NORMAL_RANGES.keys():
            if metric not in df.columns:
                continue

            # Get non-null values
            series = df[metric].dropna()
            if len(series) < self.MIN_POINTS_FOR_TREND:
                continue

            # Linear regression for trend
            x = np.arange(len(series))
            y = series.values

            slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)

            # Determine trend direction
            if p_value < 0.05 and abs(slope) > 1e-4:
                if slope > 0:
                    direction = "increasing"
                else:
                    direction = "decreasing"
            else:
                direction = "stable"

            # Calculate change percent
            current_value = float(series.iloc[-1])
            previous_value = float(series.iloc[-2]) if len(series) > 1 else None
            change_percent = None
            if previous_value and previous_value != 0:
                change_percent = ((current_value - previous_value) / previous_value) * 100

            # Trend strength based on R-squared
            trend_strength = float(r_value ** 2)

            trends.append(TrendAnalysis(
                metric=metric,
                trend_direction=direction,
                trend_strength=trend_strength,
                slope=float(slope),
                r_squared=float(r_value ** 2),
                current_value=current_value,
                previous_value=previous_value,
                change_percent=change_percent,
                is_significant=p_value < 0.05,
                p_value=float(p_value),
            ))

        return trends

    def _detect_anomalies(self, df: pd.DataFrame) -> List[AnomalyDetection]:
        """Detect anomalies in vital signs."""
        anomalies = []

        for metric, normal_range in self.NORMAL_RANGES.items():
            if metric not in df.columns or normal_range is None:
                continue

            series = df[metric].dropna()
            if len(series) < 3:
                continue

            min_normal, max_normal = normal_range

            # Check for values outside normal range
            for timestamp, value in series.items():
                if value < min_normal or value > max_normal:
                    # Determine severity
                    if value < min_normal * 0.8 or value > max_normal * 1.2:
                        severity = "severe"
                    elif value < min_normal * 0.9 or value > max_normal * 1.1:
                        severity = "moderate"
                    else:
                        severity = "mild"

                    direction = "below" if value < min_normal else "above"
                    anomalies.append(AnomalyDetection(
                        metric=metric,
                        timestamp=timestamp,
                        value=float(value),
                        expected_range=normal_range,
                        severity=severity,
                        description=f"{metric.replace('_', ' ').title()} is {direction} normal range ({min_normal}-{max_normal})",
                    ))

            # Also check for sudden changes (rolling z-score)
            if len(series) >= 5:
                rolling_mean = series.rolling(window=3, center=True).mean()
                rolling_std = series.rolling(window=3, center=True).std()

                for timestamp, value in series.items():
                    if timestamp in rolling_mean.index and timestamp in rolling_std.index:
                        mean_val = rolling_mean[timestamp]
                        std_val = rolling_std[timestamp]

                        if std_val > 0:
                            z_score = abs(value - mean_val) / std_val
                            if z_score > 2.5:  # Significant deviation
                                anomalies.append(AnomalyDetection(
                                    metric=metric,
                                    timestamp=timestamp,
                                    value=float(value),
                                    expected_range=(float(mean_val - 2*std_val), float(mean_val + 2*std_val)),
                                    severity="moderate",
                                    description=f"Sudden change in {metric.replace('_', ' ')} detected (z-score: {z_score:.1f})",
                                ))

        return anomalies

    def _generate_insights(
        self,
        trends: List[TrendAnalysis],
        anomalies: List[AnomalyDetection],
        df: pd.DataFrame
    ) -> List[HealthInsight]:
        """Generate human-readable insights from trends and anomalies."""
        insights = []

        # Trend-based insights
        for trend in trends:
            if not trend.is_significant:
                continue

            metric_name = trend.metric.replace('_', ' ').title()

            if trend.trend_direction == "increasing":
                if trend.metric in ["systolic_bp_mmhg", "diastolic_bp_mmhg", "heart_rate_bpm", "weight_kg", "bmi"]:
                    severity = "warning" if trend.trend_strength > 0.5 else "info"
                    insights.append(HealthInsight(
                        insight_type="trend",
                        title=f"{metric_name} Trending Upward",
                        description=f"Your {metric_name.lower()} has been increasing over the past period "
                                    f"(change: {trend.change_percent:.1f}% per measurement). "
                                    f"This may warrant attention.",
                        severity=severity,
                        metrics_involved=[trend.metric],
                        time_period=f"{len(df)} measurements",
                        confidence=trend.trend_strength,
                        actionable=True,
                        recommended_action="Consider discussing with your healthcare provider at your next visit.",
                    ))
                elif trend.metric in ["oxygen_saturation_pct"]:
                    # Increasing oxygen saturation is good
                    insights.append(HealthInsight(
                        insight_type="trend",
                        title=f"{metric_name} Improving",
                        description=f"Your {metric_name.lower()} has been improving "
                                    f"(+{trend.change_percent:.1f}% change). This is a positive trend.",
                        severity="info",
                        metrics_involved=[trend.metric],
                        time_period=f"{len(df)} measurements",
                        confidence=trend.trend_strength,
                        actionable=False,
                    ))

            elif trend.trend_direction == "decreasing":
                if trend.metric in ["oxygen_saturation_pct", "weight_kg"]:
                    severity = "warning" if trend.trend_strength > 0.5 else "info"
                    insights.append(HealthInsight(
                        insight_type="trend",
                        title=f"{metric_name} Declining",
                        description=f"Your {metric_name.lower()} has been decreasing "
                                    f"({trend.change_percent:.1f}% change). This may require monitoring.",
                        severity=severity,
                        metrics_involved=[trend.metric],
                        time_period=f"{len(df)} measurements",
                        confidence=trend.trend_strength,
                        actionable=True,
                        recommended_action="Consider discussing with your healthcare provider.",
                    ))

        # Anomaly-based insights
        anomaly_groups = defaultdict(list)
        for anomaly in anomalies:
            anomaly_groups[anomaly.metric].append(anomaly)

        for metric, metric_anomalies in anomaly_groups.items():
            severe_anomalies = [a for a in metric_anomalies if a.severity == "severe"]
            if severe_anomalies:
                metric_name = metric.replace('_', ' ').title()
                insights.append(HealthInsight(
                    insight_type="anomaly",
                    title=f"{metric_name} Outside Normal Range",
                    description=f"Detected {len(severe_anomalies)} severe readings for {metric_name.lower()} "
                                f"outside the normal range. Most recent: {severe_anomalies[-1].value} "
                                f"(normal: {self.NORMAL_RANGES.get(metric, (0,0))[0]}-{self.NORMAL_RANGES.get(metric, (0,0))[1]})",
                    severity="alert",
                    metrics_involved=[metric],
                    time_period=f"{len(metric_anomalies)} anomalies detected",
                    confidence=0.9,
                    actionable=True,
                    recommended_action="Contact your healthcare provider if you experience symptoms.",
                ))

        # Correlation insights (simplified)
        if "systolic_bp_mmhg" in df.columns and "heart_rate_bpm" in df.columns:
            sys_series = df["systolic_bp_mmhg"].dropna()
            hr_series = df["heart_rate_bpm"].dropna()
            if len(sys_series) > 10 and len(hr_series) > 10:
                # Align by timestamp
                common_idx = sys_series.index.intersection(hr_series.index)
                if len(common_idx) > 10:
                    corr, p_val = stats.pearsonr(sys_series[common_idx], hr_series[common_idx])
                    if abs(corr) > 0.5 and p_val < 0.05:
                        insights.append(HealthInsight(
                            insight_type="correlation",
                            title="Blood Pressure & Heart Rate Correlation",
                            description=f"Your systolic blood pressure and heart rate show a "
                                        f"{'positive' if corr > 0 else 'negative'} correlation "
                                        f"(r={corr:.2f}). This pattern may be worth discussing with your doctor.",
                            severity="info",
                            metrics_involved=["systolic_bp_mmhg", "heart_rate_bpm"],
                            time_period=f"{len(common_idx)} paired measurements",
                            confidence=abs(corr),
                            actionable=False,
                        ))

        # Milestone insights
        if "weight_kg" in df.columns:
            weight_series = df["weight_kg"].dropna()
            if len(weight_series) >= 2:
                total_change = weight_series.iloc[-1] - weight_series.iloc[0]
                if abs(total_change) >= 2:  # 2kg change
                    direction = "lost" if total_change < 0 else "gained"
                    insights.append(HealthInsight(
                        insight_type="milestone",
                        title=f"Weight Change: {abs(total_change):.1f} kg {direction}",
                        description=f"Over the analysis period, you have {direction} "
                                    f"{abs(total_change):.1f} kg. "
                                    f"Current weight: {weight_series.iloc[-1]:.1f} kg.",
                        severity="info" if abs(total_change) < 5 else "warning",
                        metrics_involved=["weight_kg"],
                        time_period=f"{len(weight_series)} measurements",
                        confidence=0.8,
                        actionable=abs(total_change) >= 5,
                        recommended_action="Consider discussing significant weight changes with your provider." if abs(total_change) >= 5 else None,
                    ))

        # Default insight if none generated
        if not insights:
            insights.append(HealthInsight(
                insight_type="info",
                title="Health Data Analysis Complete",
                description="Your vital signs have been analyzed. No significant trends or anomalies "
                            "were detected in the current data set.",
                severity="info",
                metrics_involved=[],
                time_period=f"{len(df)} measurements",
                confidence=1.0,
                actionable=False,
            ))

        return insights

    def _create_summary(
        self,
        trends: List[TrendAnalysis],
        anomalies: List[AnomalyDetection],
        insights: List[HealthInsight]
    ) -> str:
        """Create a text summary of the analysis."""
        significant_trends = [t for t in trends if t.is_significant]
        severe_anomalies = [a for a in anomalies if a.severity == "severe"]

        parts = []
        if significant_trends:
            inc = sum(1 for t in significant_trends if t.trend_direction == "increasing")
            dec = sum(1 for t in significant_trends if t.trend_direction == "decreasing")
            parts.append(f"{len(significant_trends)} significant trends detected ({inc} increasing, {dec} decreasing)")

        if severe_anomalies:
            parts.append(f"{len(severe_anomalies)} severe anomalies detected")

        if not parts:
            return "No significant trends or anomalies detected. Health metrics appear stable."

        return ". ".join(parts) + "."


# Global instance
health_insights_generator = HealthInsightsGenerator()