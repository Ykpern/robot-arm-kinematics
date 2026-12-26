"""Analyze a sequence of robot-arm waypoints, check workspace reachability, reconstruct Cartesian positions and report joint travel and numerical errors."""
import math
from arm_geometry import inverse, forward

def base_run(data):
    l1, l2 = data['links']
    rows = []
    previous = None
    travel = 0
    for target in data['targets']:
        try:
            angles = inverse(l1, l2, *target)
            point = forward(l1, l2, *angles)
            error = math.dist(point, target)
            if previous:
                travel += sum((abs(a - b) for a, b in zip(angles, previous)))
            previous = angles
            rows.append({'target': target, 'angles': list(angles), 'reconstructed': list(point), 'error': error, 'reachable': True})
        except ValueError:
            rows.append({'target': target, 'reachable': False})
    return {'waypoints': rows, 'reachable_count': sum((r['reachable'] for r in rows)), 'joint_travel_radians': round(travel, 6), 'max_error': max((r['error'] for r in rows if r['reachable']), default=None)}


from jacobian_analysis import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
