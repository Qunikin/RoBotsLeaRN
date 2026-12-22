import numpy as np
import pytest

from action_chunk import ActionChunkRunner, run_tracker


def test_queue_uses_only_n_action_steps():
    calls = {"n": 0}

    def plan():
        calls["n"] += 1
        return np.arange(8).reshape(4, 2) + 100 * calls["n"]

    runner = ActionChunkRunner(chunk_size=4, n_action_steps=2)
    actions = [runner.act(plan) for _ in range(5)]
    assert runner.policy_calls == 3
    assert actions[0].tolist() == [100, 101]
    assert actions[1].tolist() == [102, 103]
    assert actions[2].tolist() == [200, 201]
    assert actions[4].tolist() == [300, 301]


def test_invalid_action_steps():
    with pytest.raises(ValueError):
        ActionChunkRunner(chunk_size=4, n_action_steps=5)


def test_more_replanning_reduces_error_in_toy_env():
    fast = run_tracker(n_action_steps=1)
    slow = run_tracker(n_action_steps=50)
    assert fast["rmse"] < slow["rmse"]
    assert fast["policy_calls"] > slow["policy_calls"]
    assert fast["policy_calls"] == 600
    assert slow["policy_calls"] == 12
