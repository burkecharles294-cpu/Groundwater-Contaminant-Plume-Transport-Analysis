# Groundwater Contaminant Plume Transport Analysis

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![ParaView](https://img.shields.io/badge/ParaView-5.10+-green.svg)](https://www.paraview.org/)

**Author:** Charles Burke, Environmental Engineer  
**Application:** Groundwater Remediation & Contaminant Transport Modeling  
**Last Updated:** December 2025

---

## Overview

This portfolio demonstrates **groundwater contaminant plume analysis** using ParaView for environmental remediation planning. The simulation models TCE (trichloroethylene) migration through a heterogeneous aquifer over a 10-year period.

### Key Features

- 📊 **10-Timestep Plume Migration** (10-year simulation)
- 🌊 **Groundwater Flow Streamlines** showing advective transport
- ⚠️ **MCL Exceedance Mapping** for regulatory compliance
- 🎯 **Risk Index Visualization** for remediation prioritization
- 🐍 **Automated Python Analysis** script

---

## Repository Structure

```
portfolio-charles-burke-groundwater/
├── contaminant-simulation/
│   ├── generate_plume.py
│   ├── contaminant_plume.pvd
│   └── plume_XXXX.vtk (10 files)
├── scripts/
│   └── groundwater_analysis.py
├── documentation/
│   └── SOP_Groundwater_Analysis.md
├── README.md
└── LICENSE
```

---

## Quick Start

### 1. Load Time Series
```bash
paraview contaminant-simulation/contaminant_plume.pvd
```

### 2. Visualize Plume Boundary
```
Filters > Contour
Contour By: concentration
Value: 0.005 (MCL = 5 μg/L)
```

### 3. Show Groundwater Flow
```
Filters > Stream Tracer
Vectors: Velocity
```

### 4. Map Exceedance Zones
```
Filters > Threshold
Scalars: exceeds_MCL
Range: 0.5 - 1.5
```

---

## Simulation Parameters

| Parameter | Value |
|-----------|-------|
| Domain | 1000 × 1250 × 100 m |
| Aquifer Type | Sandy (K = 15 m/day) |
| Porosity | 0.30 |
| Contaminant | TCE |
| Source Concentration | 500 mg/L |
| MCL | 5 μg/L |
| Simulation Period | 10 years |

---

## Scalar Fields

| Field | Description | Units |
|-------|-------------|-------|
| `concentration` | TCE concentration | mg/L |
| `exceeds_MCL` | Regulatory exceedance flag | 0/1 |
| `risk_index` | Health risk indicator | 0-1 |
| `hydraulic_conductivity` | Aquifer K | m/day |
| `Velocity` | Groundwater flow vector | m/day |

---

## ParaView Workflows

1. **Contour** - Plume boundary delineation
2. **Stream Tracer** - Groundwater flow paths
3. **Threshold** - Exceedance zone extraction
4. **Slice** - Cross-sectional analysis

---

## Applications

- Remedial Investigation/Feasibility Study (RI/FS)
- Monitored Natural Attenuation (MNA) assessment
- Pump-and-treat system design
- Regulatory compliance reporting

---

## License

MIT License - see [LICENSE](LICENSE) for details.

---

**Charles Burke**  
Environmental Engineer

*Part of the Environmental Engineering Portfolio*
