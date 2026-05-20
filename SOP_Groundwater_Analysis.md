# Technical Standard Operating Procedure (SOP)
## Groundwater Contaminant Plume Analysis in ParaView

**Document Number:** SOP-ENV-GW-001  
**Version:** 1.0  
**Effective Date:** December 2025  
**Author:** Charles Burke, Environmental Engineer  
**Classification:** Environmental Remediation Protocol

---

## 1. Purpose and Scope

This SOP establishes workflows for visualizing and analyzing **groundwater contaminant plumes** using ParaView. The procedures support:

- **Plume delineation** using concentration isosurfaces
- **Flow path visualization** with streamlines
- **Regulatory compliance** mapping (MCL exceedance zones)
- **Risk assessment** for remediation planning

### 1.1 Applicable Standards

- EPA Method 8260: Volatile Organic Compounds (VOCs)
- 40 CFR 141: National Primary Drinking Water Regulations
- ASTM E1689: Standard Guide for Developing Conceptual Site Models

---

## 2. Input Data

### 2.1 Time Series Dataset

| File | Description |
|------|-------------|
| `contaminant_plume.pvd` | 10-year plume migration |
| `plume_XXXX.vtk` | Individual timesteps |

### 2.2 Simulation Parameters

| Parameter | Value |
|-----------|-------|
| Domain | 1000 × 1250 × 100 m |
| Grid | 40 × 50 × 20 (40,000 pts) |
| Aquifer K | 15 m/day |
| Contaminant | TCE (500 mg/L source) |
| MCL | 5 μg/L |

---

## 3. Procedure 1: Plume Boundary Isosurfaces

### 3.1 MCL Boundary

```
Filters > Contour
Contour By: concentration
Value: 0.005 (5 μg/L = 0.005 mg/L)
```

### 3.2 Cleanup Target

```
Value: 0.05 (50 μg/L)
```

---

## 4. Procedure 2: Groundwater Flow Streamlines

### 4.1 Create Seed Line

```
Sources > Line
Point1: (0, 200, -50)
Point2: (0, 1000, -50)
Resolution: 15
```

### 4.2 Generate Streamlines

```
Filters > Stream Tracer With Custom Source
Vectors: Velocity
Max Length: 1500 m
```

---

## 5. Procedure 3: Exceedance Zone Mapping

```
Filters > Threshold
Scalars: exceeds_MCL
Range: 0.5 - 1.5
```

This extracts all cells where concentration exceeds the MCL.

---

## 6. Procedure 4: Risk Assessment

```
Filters > Threshold
Scalars: risk_index
Range: 0.5 - 1.0 (High Risk)
```

| Risk Index | Action Level |
|------------|--------------|
| 0 - 0.3 | Monitor |
| 0.3 - 0.5 | Evaluate |
| 0.5 - 1.0 | Remediate |

---

## 7. Deliverables

- [ ] Plume extent maps (plan view)
- [ ] Cross-sections through plume
- [ ] MCL exceedance timeline
- [ ] Streamline visualization
- [ ] Risk zone delineation

---

## 8. References

1. EPA (2022). Ground Water Issue: Monitored Natural Attenuation
2. Domenico, P.A. (1987). Ground Water, 25(2):145-153

---

*© 2025 Charles Burke. Licensed under MIT License.*
