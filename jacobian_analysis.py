"""Manipulator Jacobian singularity and manipulability analysis."""

from math import sin,cos
from arm_geometry import inverse

def jacobian(l1,l2,a,b):
    return [[-l1*sin(a)-l2*sin(a+b),-l2*sin(a+b)],
            [l1*cos(a)+l2*cos(a+b),l2*cos(a+b)]]
def analyze(data):
    l1,l2=data["links"]; rows=[]
    for x,y in data["targets"]:
        try:
            angles=inverse(l1,l2,x,y)
            if angles is None: raise ValueError("Unreachable")
            a,b=angles
            matrix=jacobian(l1,l2,a,b)
            determinant=matrix[0][0]*matrix[1][1]-matrix[0][1]*matrix[1][0]
            rows.append({"target":[x,y],"reachable":True,"jacobian":matrix,
                         "manipulability":abs(determinant),"singular":abs(determinant)<1e-8})
        except (ValueError,TypeError):
            rows.append({"target":[x,y],"reachable":False})
    return {"targets":rows}
