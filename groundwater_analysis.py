"""
Groundwater Contaminant Plume Analysis Script
ParaView Python Automation for Environmental Remediation Assessment

Author: Charles Burke, Environmental Engineer
Purpose: Plume delineation, risk mapping, and remediation planning

Usage:
  pvpython groundwater_analysis.py
  OR in ParaView: Tools > Python Shell > Run Script
"""

try:
    from paraview.simple import *
except ImportError:
    print("ParaView not available - running standalone")

import math
import os

# Regulatory thresholds (TCE)
MCL = 5.0           # μg/L - Maximum Contaminant Level
CLEANUP_TARGET = 50.0  # μg/L - Remediation goal

def run_groundwater_analysis():
    """Complete groundwater plume analysis in ParaView."""
    
    print("="*60)
    print("GROUNDWATER CONTAMINANT PLUME ANALYSIS")
    print("Environmental Remediation Assessment")
    print("="*60)
    
    # Load data
    pvd_file = "contaminant_plume.pvd"
    if not os.path.exists(pvd_file):
        pvd_file = "../contaminant-simulation/contaminant_plume.pvd"
    
    if not os.path.exists(pvd_file):
        print(f"ERROR: Cannot find {pvd_file}")
        return
    
    plume = PVDReader(FileName=pvd_file)
    RenameSource("Contaminant_Plume", plume)
    
    time_steps = plume.TimestepValues
    print(f"\n  Loaded: {len(time_steps)} timesteps")
    print(f"  Time range: {time_steps[0]/365:.1f} to {time_steps[-1]/365:.1f} years")
    
    time_keeper = GetTimeKeeper()
    
    # =========================================================================
    # WORKFLOW 1: PLUME BOUNDARY ISOSURFACES
    # =========================================================================
    print("\n--- Workflow 1: Plume Delineation (Isosurfaces) ---")
    
    # MCL boundary
    iso_mcl = Contour(Input=plume)
    iso_mcl.ContourBy = ['POINTS', 'concentration']
    iso_mcl.Isosurfaces = [MCL / 1000]  # Convert to mg/L
    RenameSource("MCL_Boundary", iso_mcl)
    UpdatePipeline(proxy=iso_mcl)
    print(f"  Created MCL boundary isosurface ({MCL} μg/L)")
    
    # Cleanup target boundary
    iso_cleanup = Contour(Input=plume)
    iso_cleanup.ContourBy = ['POINTS', 'concentration']
    iso_cleanup.Isosurfaces = [CLEANUP_TARGET / 1000]
    RenameSource("Cleanup_Target_Boundary", iso_cleanup)
    UpdatePipeline(proxy=iso_cleanup)
    print(f"  Created cleanup target isosurface ({CLEANUP_TARGET} μg/L)")
    
    # =========================================================================
    # WORKFLOW 2: GROUNDWATER FLOW STREAMLINES
    # =========================================================================
    print("\n--- Workflow 2: Groundwater Flow (Streamlines) ---")
    
    # Create seed points for streamlines
    line_source = Line()
    line_source.Point1 = [0, 200, -50]
    line_source.Point2 = [0, 1000, -50]
    line_source.Resolution = 15
    RenameSource("Streamline_Seeds", line_source)
    
    streamlines = StreamTracerWithCustomSource(Input=plume, SeedSource=line_source)
    streamlines.Vectors = ['POINTS', 'Velocity']
    streamlines.MaximumStreamlineLength = 1500
    RenameSource("Groundwater_Flow", streamlines)
    UpdatePipeline(proxy=streamlines)
    print("  Created groundwater flow streamlines")
    
    # =========================================================================
    # WORKFLOW 3: EXCEEDANCE ZONE MAPPING
    # =========================================================================
    print("\n--- Workflow 3: Regulatory Exceedance Zones ---")
    
    exceedance = Threshold(Input=plume)
    exceedance.Scalars = ['POINTS', 'exceeds_MCL']
    exceedance.LowerThreshold = 0.5
    exceedance.UpperThreshold = 1.5
    exceedance.ThresholdMethod = 'Between'
    RenameSource("MCL_Exceedance_Zone", exceedance)
    UpdatePipeline(proxy=exceedance)
    
    exc_data = servermanager.Fetch(exceedance)
    n_exceed = exc_data.GetNumberOfPoints() if exc_data else 0
    print(f"  Cells exceeding MCL: {n_exceed:,}")
    
    # =========================================================================
    # WORKFLOW 4: RISK INDEX VISUALIZATION
    # =========================================================================
    print("\n--- Workflow 4: Health Risk Assessment ---")
    
    high_risk = Threshold(Input=plume)
    high_risk.Scalars = ['POINTS', 'risk_index']
    high_risk.LowerThreshold = 0.5
    high_risk.UpperThreshold = 1.0
    high_risk.ThresholdMethod = 'Between'
    RenameSource("High_Risk_Zone", high_risk)
    UpdatePipeline(proxy=high_risk)
    
    risk_data = servermanager.Fetch(high_risk)
    n_high_risk = risk_data.GetNumberOfPoints() if risk_data else 0
    print(f"  High risk cells: {n_high_risk:,}")
    
    # =========================================================================
    # PLUME MIGRATION ANALYSIS
    # =========================================================================
    print("\n--- Plume Migration Timeline ---")
    
    for t_idx, t_val in enumerate(time_steps):
        time_keeper.Time = t_val
        UpdatePipeline(proxy=plume)
        
        # Count exceedances at each timestep
        UpdatePipeline(proxy=exceedance)
        data = servermanager.Fetch(exceedance)
        n = data.GetNumberOfPoints() if data else 0
        
        years = t_val / 365
        print(f"  Year {years:5.1f}: {n:,} cells exceed MCL")
    
    # =========================================================================
    # SUMMARY
    # =========================================================================
    print("\n" + "="*60)
    print("ANALYSIS SUMMARY")
    print("="*60)
    print(f"\nContaminant: Trichloroethylene (TCE)")
    print(f"MCL Standard: {MCL} μg/L")
    print(f"Simulation Period: {time_steps[-1]/365:.0f} years")
    print(f"\nFinal Plume Status:")
    print(f"  Cells exceeding MCL: {n_exceed:,}")
    print(f"  High risk cells: {n_high_risk:,}")
    print("\nRemediation Recommendations:")
    print("  1. Pump-and-treat at downgradient wells")
    print("  2. Monitor quarterly at compliance points")
    print("  3. Evaluate natural attenuation potential")


def standalone_analysis():
    """Standalone analysis without ParaView."""
    print("="*60)
    print("STANDALONE GROUNDWATER ANALYSIS")
    print("="*60)
    
    vtk_dir = "."
    if not os.path.exists("plume_0000.vtk"):
        vtk_dir = "../contaminant-simulation"
    
    for t_idx in range(10):
        filename = os.path.join(vtk_dir, f"plume_{t_idx:04d}.vtk")
        if not os.path.exists(filename):
            continue
        
        max_conc = 0
        exceed_count = 0
        
        with open(filename, 'r') as f:
            reading_conc = False
            for line in f:
                if "SCALARS concentration" in line:
                    reading_conc = True
                    continue
                elif line.startswith("SCALARS"):
                    reading_conc = False
                elif line.startswith("LOOKUP_TABLE"):
                    continue
                
                if reading_conc:
                    try:
                        val = float(line.strip())
                        if val > max_conc:
                            max_conc = val
                        if val > MCL / 1000:
                            exceed_count += 1
                    except:
                        pass
        
        years = t_idx * 10 / 9
        print(f"  Year {years:.1f}: Max={max_conc*1000:.1f} μg/L, Exceed MCL: {exceed_count}")


if __name__ == "__main__":
    try:
        from paraview.simple import GetActiveSource
        run_groundwater_analysis()
    except ImportError:
        standalone_analysis()
