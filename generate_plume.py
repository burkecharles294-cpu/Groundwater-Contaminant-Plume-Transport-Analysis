"""
Groundwater Contaminant Plume Transport Analysis
Environmental Engineering FEA Post-Processing for Remediation Planning

Author: Charles Burke, Environmental Engineer
Application: ParaView Groundwater Modeling & Contaminant Visualization
"""
import math
import os

# ============================================================================
# SIMULATION PARAMETERS (Compact for professional delivery)
# ============================================================================

NUM_TIMESTEPS = 10
TIME_START = 0.0
TIME_END = 3650.0  # days (10 years)
DT = (TIME_END - TIME_START) / (NUM_TIMESTEPS - 1)

# Domain (aquifer extent)
nx, ny, nz = 40, 50, 20
spacing_x, spacing_y, spacing_z = 25, 25, 5  # meters
origin = (0, 0, -100)  # Below ground surface

# Aquifer properties
AQUIFER_THICKNESS = 100        # m
HYDRAULIC_CONDUCTIVITY = 15    # m/day (sandy aquifer)
POROSITY = 0.30
HYDRAULIC_GRADIENT = 0.005     # Regional gradient (toward east)
GROUNDWATER_VELOCITY = HYDRAULIC_CONDUCTIVITY * HYDRAULIC_GRADIENT / POROSITY

# Contaminant source (industrial spill)
SOURCE_LOCATION = (200, 400, -50)  # x, y, z in meters
SOURCE_CONCENTRATION = 500    # mg/L (TCE - trichloroethylene)
SOURCE_RADIUS = 30            # m
RELEASE_DURATION = 365        # days (1 year continuous release)

# Transport parameters
LONGITUDINAL_DISPERSIVITY = 10   # m
TRANSVERSE_DISPERSIVITY = 1      # m
RETARDATION_FACTOR = 1.5         # Sorption
DECAY_RATE = 0.0005              # 1/day (biodegradation)

# Regulatory limits
MCL = 5.0  # Maximum Contaminant Level (μg/L for TCE)
CLEANUP_TARGET = 50.0  # μg/L (remediation goal)

# Remediation wells
PUMP_WELLS = [
    {"location": (400, 500, -50), "rate": 200},  # m³/day
    {"location": (450, 600, -50), "rate": 150},
]

def distance_3d(x, y, z, cx, cy, cz):
    return math.sqrt((x-cx)**2 + (y-cy)**2 + (z-cz)**2)

def aquifer_properties(x, y, z):
    """
    Define heterogeneous aquifer properties.
    Returns: (K, porosity, soil_type)
    """
    # Layered aquifer
    depth = -z
    
    if depth < 30:
        # Upper sand layer
        K = 20 + 5 * math.sin(x/100)
        n = 0.32
        soil = 1  # Sand
    elif depth < 60:
        # Middle silty sand
        K = 8 + 3 * math.sin(y/80)
        n = 0.28
        soil = 2  # Silty sand
    else:
        # Lower sand/gravel
        K = 25
        n = 0.35
        soil = 3  # Sand/gravel
    
    return K, n, soil

def groundwater_flow(x, y, z):
    """
    Calculate groundwater velocity field.
    Returns velocity vector (vx, vy, vz).
    """
    K, n, _ = aquifer_properties(x, y, z)
    
    # Regional flow (toward east/+x with slight northward component)
    base_vx = K * HYDRAULIC_GRADIENT / n
    base_vy = K * 0.001 / n  # Slight northward component
    base_vz = 0
    
    # Influence of pumping wells
    for well in PUMP_WELLS:
        wx, wy, wz = well["location"]
        Q = well["rate"]
        
        r = distance_3d(x, y, z, wx, wy, wz)
        if r > 5:  # Avoid singularity
            # Radial flow toward well
            factor = Q / (4 * math.pi * AQUIFER_THICKNESS * K * r)
            base_vx += factor * (wx - x) / r * 50
            base_vy += factor * (wy - y) / r * 50
    
    return (base_vx, base_vy, base_vz)

def contaminant_transport(x, y, z, time_days):
    """
    Analytical solution for contaminant transport (Domenico model).
    Returns concentration in mg/L.
    """
    if time_days <= 0:
        return 0
    
    # Distance from source
    sx, sy, sz = SOURCE_LOCATION
    dx = x - sx
    dy = y - sy
    dz = z - sz
    
    # Effective velocity (retarded)
    v_eff = GROUNDWATER_VELOCITY / RETARDATION_FACTOR
    
    # Travel time
    if dx < 0:
        return 0  # Upgradient
    
    # Dispersion coefficients
    Dx = LONGITUDINAL_DISPERSIVITY * v_eff
    Dy = TRANSVERSE_DISPERSIVITY * v_eff
    Dz = TRANSVERSE_DISPERSIVITY * v_eff * 0.1
    
    # Decay
    decay_factor = math.exp(-DECAY_RATE * time_days)
    
    # Source term (pulse or continuous)
    if time_days < RELEASE_DURATION:
        source_factor = 1.0
    else:
        source_factor = 0.3  # Residual source
    
    # Domenico analytical solution (simplified)
    t = time_days
    
    # Longitudinal spreading
    if 4 * Dx * t > 0:
        x_term = math.erfc((dx - v_eff * t) / (2 * math.sqrt(Dx * t)))
    else:
        x_term = 0
    
    # Transverse spreading
    if Dy > 0 and t > 0:
        y_spread = math.sqrt(4 * Dy * t)
        y_term = math.exp(-dy**2 / (4 * Dy * t + 1))
    else:
        y_term = 1
    
    # Vertical spreading
    if Dz > 0 and t > 0:
        z_term = math.exp(-dz**2 / (4 * Dz * t + 1))
    else:
        z_term = 1
    
    # Combined concentration
    C = SOURCE_CONCENTRATION * source_factor * x_term * y_term * z_term * decay_factor
    
    # Add source zone
    r_source = distance_3d(x, y, z, sx, sy, sz)
    if r_source < SOURCE_RADIUS and time_days < RELEASE_DURATION * 2:
        C = max(C, SOURCE_CONCENTRATION * 0.8 * math.exp(-r_source / SOURCE_RADIUS))
    
    return max(0, min(C, SOURCE_CONCENTRATION))

def calculate_risk_index(concentration):
    """Calculate health risk index based on concentration."""
    if concentration < MCL:
        return 0  # Safe
    elif concentration < CLEANUP_TARGET:
        return (concentration - MCL) / (CLEANUP_TARGET - MCL) * 0.5
    else:
        return 0.5 + 0.5 * min(1, (concentration - CLEANUP_TARGET) / 200)

def write_vtk_file(filename, data, title):
    """Write VTK structured points file."""
    with open(filename, 'w') as f:
        f.write("# vtk DataFile Version 3.0\n")
        f.write(f"{title}\n")
        f.write("ASCII\nDATASET STRUCTURED_POINTS\n")
        f.write(f"DIMENSIONS {nx} {ny} {nz}\n")
        f.write(f"ORIGIN {origin[0]} {origin[1]} {origin[2]}\n")
        f.write(f"SPACING {spacing_x} {spacing_y} {spacing_z}\n")
        f.write(f"POINT_DATA {nx*ny*nz}\n")
        
        for name, values in data.items():
            if name == "Velocity":
                f.write(f"VECTORS {name} float\n")
                for v in values:
                    f.write(f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
            else:
                f.write(f"SCALARS {name} float\nLOOKUP_TABLE default\n")
                for v in values:
                    f.write(f"{v:.6f}\n")

# ============================================================================
# MAIN GENERATION
# ============================================================================

print("="*65)
print("GROUNDWATER CONTAMINANT PLUME TRANSPORT ANALYSIS")
print("Environmental Engineering Remediation Modeling")
print("="*65)
print(f"\nAquifer: Sandy, K={HYDRAULIC_CONDUCTIVITY} m/day")
print(f"Contaminant: TCE, Source={SOURCE_CONCENTRATION} mg/L")
print(f"MCL: {MCL} μg/L | Cleanup Target: {CLEANUP_TARGET} μg/L")
print(f"\nGenerating {NUM_TIMESTEPS} timesteps ({TIME_END/365:.0f} years)...")

max_plume_extent = 0

for t_idx in range(NUM_TIMESTEPS):
    time_days = TIME_START + t_idx * DT
    time_years = time_days / 365
    
    print(f"\n  Timestep {t_idx}: t = {time_years:.1f} years ({time_days:.0f} days)")
    
    data = {
        "soil_type": [], "concentration": [], "exceeds_MCL": [],
        "risk_index": [], "hydraulic_conductivity": [],
        "travel_time": [], "Velocity": []
    }
    
    max_conc = 0
    mcl_count = 0
    
    for k in range(nz):
        z = origin[2] + k * spacing_z
        for j in range(ny):
            y = origin[1] + j * spacing_y
            for i in range(nx):
                x = origin[0] + i * spacing_x
                
                K, n, soil = aquifer_properties(x, y, z)
                vel = groundwater_flow(x, y, z)
                conc = contaminant_transport(x, y, z, time_days)
                risk = calculate_risk_index(conc)
                
                exceeds = 1.0 if conc > MCL else 0.0
                
                # Travel time from source
                sx, sy, sz = SOURCE_LOCATION
                dist = distance_3d(x, y, z, sx, sy, sz)
                travel_t = dist / max(GROUNDWATER_VELOCITY, 0.01)
                
                data["soil_type"].append(soil)
                data["concentration"].append(conc)
                data["exceeds_MCL"].append(exceeds)
                data["risk_index"].append(risk)
                data["hydraulic_conductivity"].append(K)
                data["travel_time"].append(travel_t)
                data["Velocity"].append(vel)
                
                if conc > max_conc:
                    max_conc = conc
                if exceeds > 0:
                    mcl_count += 1
                
                # Track plume extent
                if conc > MCL:
                    plume_dist = distance_3d(x, y, z, *SOURCE_LOCATION)
                    if plume_dist > max_plume_extent:
                        max_plume_extent = plume_dist
    
    filename = f"plume_{t_idx:04d}.vtk"
    write_vtk_file(filename, data, f"Contaminant Plume | t = {time_years:.1f} years")
    print(f"    Created: {filename}")
    print(f"    Max concentration: {max_conc:.1f} mg/L")
    print(f"    Cells exceeding MCL: {mcl_count:,}")

# ============================================================================
# GENERATE PVD FILE
# ============================================================================

print("\nGenerating PVD time series file...")

pvd = '<?xml version="1.0"?>\n<VTKFile type="Collection" version="0.1">\n  <Collection>\n'
for t_idx in range(NUM_TIMESTEPS):
    time_days = TIME_START + t_idx * DT
    pvd += f'    <DataSet timestep="{time_days:.1f}" file="plume_{t_idx:04d}.vtk"/>\n'
pvd += '  </Collection>\n</VTKFile>\n'

with open("contaminant_plume.pvd", "w") as f:
    f.write(pvd)
print("  Created: contaminant_plume.pvd")

# ============================================================================
# SUMMARY
# ============================================================================

print("\n" + "="*65)
print("GENERATION COMPLETE")
print("="*65)
print(f"Domain: {nx*spacing_x}m x {ny*spacing_y}m x {nz*spacing_z}m")
print(f"Grid: {nx} x {ny} x {nz} = {nx*ny*nz:,} points")
print(f"Timesteps: {NUM_TIMESTEPS} (0 to {TIME_END/365:.0f} years)")
print(f"Maximum plume extent: {max_plume_extent:.0f} m from source")
print(f"\nFiles: contaminant_plume.pvd + {NUM_TIMESTEPS} VTK files")
