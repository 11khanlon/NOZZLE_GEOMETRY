#%%
'''
 PARAMETRIC CONICAL NOZZLE GENERATOR
 L-DED / Inconel 718 Geometry Framework

Geometry Options:

1. conical_nozzle_core_hollow()
   -> Diverging section only (hollow)

2. conical_nozzle_core_solid()
   -> Diverging section only (solid)

 3. conical_nozzle_hollow()
   -> Converging + diverging (hollow)

4. conical_nozzle_solid()
  -> Converging + diverging (solid)

'''

import cadquery as cq
from cadquery import exporters
import math
import numpy as np

#%%
# ===========================
#Create Nozzle Paramter Class

class NozzleParameters:

    def __init__(self,
                 Rt,epsilon,theta_d, wall_thickness, 
                 export_name, theta_c, sigma):

        self.Rt = Rt
        self.epsilon = epsilon
        self.theta_d = theta_d
        self.wall_thickness = wall_thickness
        self.export_name = export_name
        self.theta_c = theta_c
        self.sigma = sigma


        # Derived Quantities
        self.theta_rad = math.radians(theta_d)
        self.theta_c_rad = math.radians(theta_c)

        self.Re = Rt * math.sqrt(epsilon)
        self.Rc = self.Rt *math.sqrt(self.sigma)

        self.Ld = (self.Re - Rt) / math.tan(self.theta_rad)

        self.Lc = 0.5 * self.Ld


#%%
# ===========================
#Create 2D Geometry


def create_diverging_profile(params):

    """
    Creates diverging nozzle profile only
    Create points (z, r) 
    """

    pts = [
    (0, params.Re),
    (params.Ld, params.Rt)
    ]

    return pts


#%%
# ===========================
# Create Full Profile

def create_full_profile(params):

    """
    Creates converging + diverging profile
    """

    pts = [
        (0, params.Re),
        (params.Ld, params.Rt),
        (params.Ld + params.Lc, params.Rc)
    ]

    return pts

#%%
# ===========================
# Revolve Generated Profile Function

def revolve_profile(profile_pts):

    """
    Revolve nozzle profile around Z-axis
    """

    profile = (
        cq.Workplane("XZ")
        .polyline(profile_pts)
        .lineTo(profile_pts[-1][0], 0)
        .lineTo(profile_pts[0][0], 0)
        .close()
    )

    solid = profile.revolve(
        360,
        (0, 0, 0),
        (1, 0, 0)
    )

    solid = solid.rotate(
    (0,0,0),
    (0,1,0),
    -90
    )


    return solid

#%%
# ===========================
# Create Hollow Structure, Offset the inner profile and subtract outer - inner 

def create_hollow_structure(inner_pts, wall_thickness):

    """
    Creates hollow nozzle geometry
    """

    # Inner solid
    inner_solid = revolve_profile(inner_pts)

    # Outer wall offset
    outer_pts = []

    for z, r in inner_pts:
        outer_pts.append((z, r + wall_thickness))

    outer_solid = revolve_profile(outer_pts)

    hollow_part = outer_solid.cut(inner_solid)

    return hollow_part


#%%
# Export Geometry Function

def export_geometry(nozzle, export_name):

    # Export STL
    exporters.export(
        nozzle,
        export_name,
        tolerance=0.01,
        angularTolerance=0.1
    )

    # Create STEP filename
    step_name = export_name.replace(".stl", ".step")

    # Export STEP
    exporters.export(nozzle, step_name)

    print(f"STL Exported:  {export_name}")
    print(f"STEP Exported: {step_name}")

#%%
# ===========================
# GEOMETRY TYPE 1
# DIVERGING ONLY + HOLLOW


def conical_nozzle_core_hollow(params):

    profile_pts = create_diverging_profile(params)

    nozzle = create_hollow_structure(
        profile_pts,
        params.wall_thickness
    )

    export_geometry(nozzle, params.export_name)


    return nozzle

# =====================================
# GEOMETRY TYPE 2
# DIVERGING ONLY + SOLID

def conical_nozzle_core_solid(params):

    profile_pts = create_diverging_profile(params)

    nozzle = revolve_profile(profile_pts)

    export_geometry(nozzle, params.export_name)

    return nozzle

# ==============================
# GEOMETRY TYPE 3
# FULL NOZZLE + HOLLOW


def conical_nozzle_hollow(params):

    profile_pts = create_full_profile(params)

    nozzle = create_hollow_structure(
        profile_pts,
        params.wall_thickness
    )

    export_geometry(nozzle, params.export_name)

    return nozzle

# ==========================
# GEOMETRY TYPE 4
# FULL NOZZLE + SOLID


def conical_nozzle_solid(params):

    profile_pts = create_full_profile(params)

    nozzle = revolve_profile(profile_pts)

    export_geometry(nozzle, params.export_name)

    return nozzle

# ===========================
# EXAMPLE USAGE


params = NozzleParameters(

    # ---- Core Geometry ----
    Rt = 10,
    theta_d= 22,
    epsilon= 6,
    wall_thickness= 4,
    theta_c = 30 ,
    sigma = 3 ,

    # ---- STL Export ----
    export_name="conical_nozzle_core_hollow.stl"
)


#%%
# ===========================
# SELECT GEOMETRY TYPE


# 1. Diverging only hollow
nozzle = conical_nozzle_core_hollow(params)

# 2. Diverging only solid
#nozzle = conical_nozzle_core_solid(params)

# 3. Full nozzle hollow
#nozzle = conical_nozzle_hollow(params)

# 4. Full nozzle solid
#nozzle = conical_nozzle_solid(params)

# Print Summary
print("===================================")
print("Nozzle Generated Successfully")
print("===================================")

print(f"Throat Radius (Rt): {params.Rt} mm")
print(f"Exit Radius   (Re): {params.Re:.2f} mm")
print(f"Divergence Angle : {params.theta_d} deg")
print(f"Divergence Length: {params.Ld} mm")
print(f"Wall Thickness  : {params.wall_thickness} mm")
print(f"Export File     : {params.export_name}")