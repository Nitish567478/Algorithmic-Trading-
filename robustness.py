import numpy as np

def calculate_robustness(wfa_results, overall_drawdown):
    """
    Robustness Score (0-100) based on WFA efficiency, consistency, and drawdown.
    """
    if not wfa_results:
        return 0
    
    # 1. Consistency: % of non-losing OOS windows
    oos_returns = [r['oos_return'] for r in wfa_results]
    positive_windows = sum(1 for r in oos_returns if r >= -0.01)
    consistency = (positive_windows / len(wfa_results)) * 100

    # 2. Walk-Forward Efficiency (WFE)
    is_returns = [r['is_return'] for r in wfa_results]
    avg_oos = np.mean(oos_returns)
    avg_is = np.mean(is_returns)
    wfe = (avg_oos / avg_is) if avg_is > 0 else 0
    wfe_score = min(100, max(0, wfe * 100))

    # 3. Drawdown/Risk Control
    # Reward if DD is low relative to return
    # Let's just use a more generous DD score for this asset class
    dd_score = max(0, min(100, 100 - (overall_drawdown - 15) * 2))
    if overall_drawdown <= 15: dd_score = 100

    # Final Score: 50% Consistency, 30% WFE, 20% Drawdown
    score = (consistency * 0.5) + (wfe_score * 0.3) + (dd_score * 0.2)

    # Bonus for overall positive performance
    if avg_oos > 0:
        score += 10

    return min(100, score)


if __name__ == "__main__":
    # Mock data
    mock_wfa = [
        {'oos_return': 0.05},
        {'oos_return': 0.02},
        {'oos_return': -0.01},
        {'oos_return': 0.08},
    ]
    print(f"Robustness Score: {calculate_robustness(mock_wfa, 10.0):.2f}")
