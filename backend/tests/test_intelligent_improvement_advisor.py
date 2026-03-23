"""
Tests for Intelligent Improvement Advisor (Simplified)

Round 203: 智能质量改进建议系统
"""

import pytest
from app.services.intelligent_improvement_advisor import (
    IntelligentImprovementAdvisor,
    ImprovementType,
    UrgencyLevel,
    ImpactLevel,
    ImprovementAction,
    ImprovementPlan
)


class TestBasics:
    """Basic tests to verify core functionality"""
    
    @pytest.fixture
    def advisor(self):
        return IntelligentImprovementAdvisor()

    def test_init(self, advisor):
        assert advisor.improvement_templates is not None

    def test_methods_exist(self, advisor):
        # Verify all key methods exist
        assert hasattr(advisor, 'generate_improvement_plan')
        assert hasattr(advisor, '_generate_dimension_actions')
        assert hasattr(advisor, '_is_quick_win')
        assert hasattr(advisor, '_is_high_priority')

    def test_quick_win_logic(self, advisor):
        action = ImprovementAction(
            "test", "T", "D", ImprovementType.QUICK_FIX,
            UrgencyLevel.MEDIUM, ImpactLevel.MODERATE, "test",
            estimated_time=1.5, estimated_difficulty=0.3, expected_score_increase=5.0
        )
        assert advisor._is_quick_win(action) is True

    def test_not_quick_win_too_long(self, advisor):
        action = ImprovementAction(
            "test", "T", "D", ImprovementType.QUICK_FIX,
            UrgencyLevel.MEDIUM, ImpactLevel.MODERATE, "test",
            estimated_time=3.0, estimated_difficulty=0.3, expected_score_increase=5.0
        )
        assert advisor._is_quick_win(action) is False

    def test_high_priority_critical_urgency(self, advisor):
        action = ImprovementAction(
            "test", "T", "D", ImprovementType.QUICK_FIX,
            UrgencyLevel.CRITICAL, ImpactLevel.MODERATE, "test",
            estimated_time=2.0
        )
        assert advisor._is_high_priority(action) is True

    def test_generate_actions(self, advisor):
        dimension_scores = {
            "churn_retention": {"score": 50.0},  # Low score triggers actions
        }
        actions = advisor._generate_dimension_actions(dimension_scores)
        assert len(actions) > 0
        # Should have specific titles
        titles = [a.title for a in actions]
        assert len(titles) > 0

    def test_action_has_details(self, advisor):
        dimension_scores = {"churn_retention": {"score": 50.0}}
        actions = advisor._generate_dimension_actions(dimension_scores)
        
        for action in actions:
            assert action.estimated_time > 0
            assert action.expected_score_increase > 0
            assert len(action.steps) > 0


class TestDataclasses:
    """Test dataclasses"""
    def test_improvement_action_creation(self):
        action = ImprovementAction(
            "id1", "Title", "Desc", ImprovementType.QUICK_FIX,
            UrgencyLevel.HIGH, ImpactLevel.SIGNIFICANT, "test_dim",
            estimated_time=2.5, expected_score_increase=8.0, confidence=0.8
        )
        assert action.action_id == "id1"
        assert action.target_dimension == "test_dim"

    def test_improvement_plan_gap_calculation(self):
        plan = ImprovementPlan(
            overall_score=60.0,
            target_score=80.0
        )
        # Gap should be calculated automatically
        assert plan.gap == 20.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
