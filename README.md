# Agro-Spider: Terrain-Adaptive Hexapod with Sensor-Driven Gait

## Project Overview

Agro-Spider is an undergraduate robotics research project investigating terrain-adaptive locomotion for a six-legged agricultural robot using ROS 2 Jazzy and Gazebo Harmonic.

The project focuses on hexapod locomotion, gait generation, joint coordination, IMU-based terrain sensing and simulation-based performance evaluation across different terrain conditions.

## Project Objectives

- Develop a six-legged robotic simulation model.
- Implement and investigate different hexapod walking patterns.
- Evaluate locomotion across different agricultural terrain configurations.
- Investigate IMU-based terrain sensing and gait selection.
- Analyse robot displacement, orientation, stability and walking performance.

## Robot Specifications

| Parameter | Specification |
|---|---|
| Robot type | Hexapod |
| Number of legs | 6 |
| Degrees of freedom | 18 |
| Joints per leg | 3 |
| Joint configuration | Coxa, Femur and Tibia |
| Sensor | Simulated IMU |
| Middleware | ROS 2 Jazzy |
| Simulator | Gazebo Harmonic |
| Operating system | Ubuntu 24.04 / WSL |
| Robot description | URDF/Xacro |

## Gait Implementations

The repository contains implementations and experimental development scripts for:

- **Tripod Gait:** Coordinated movement using two alternating groups of three legs.
- **Wave Gait:** Sequential leg movement following a metachronal pattern.
- **Ripple Gait:** Overlapping sequential leg movement.
- **Crab Gait:** Sideways locomotion without changing the intended body heading.

The repository preserves original implementations, optimisation attempts, propulsion tests and previous development versions.

## Terrain Environments

The following simulation environments are included:

- Flat terrain
- 5-degree uphill terrain
- 5-degree downhill terrain
- Uneven terrain
- Furrowed agricultural terrain

## Key Technical Features

- 18-DOF hexapod simulation model.
- ROS 2 joint trajectory control.
- Python-based gait-generation scripts.
- IMU sensor integration.
- Experimental gait-selection logic.
- Custom Gazebo terrain environments.
- Robot position and orientation logging.
- Experimental performance analysis.
- Comparative graphs and visualisations.

## Repository Structure

| Directory | Description |
|---|---|
| `src/` | ROS 2 robot description package, URDF/Xacro and controller configurations |
| `scripts/` | Gait algorithms, controller scripts and experimental tools |
| `terrains/` | Gazebo SDF terrain environments |
| `experiments/` | Original experimental recordings and CSV datasets |
| `analysis/` | Data analysis scripts, results and graphs |
| `scripts_backup_before_uneven_fix_20261125/` | Historical development scripts and backup implementations |
| `.gitignore` | Git file-exclusion configuration |

## Experimental Evaluation

The project investigates locomotion performance using the following indicators:

- Forward displacement
- Lateral displacement
- Walking velocity
- Body roll and pitch
- Heading variation
- Directional drift
- Gait-cycle performance
- Terrain interaction
- IMU sensor response

Experimental recordings and analysis files are preserved for research traceability.

## Research Contributions

- Development of an 18-DOF hexapod simulation environment.
- Implementation and investigation of four classical locomotion patterns.
- Development of multiple agricultural terrain configurations.
- Integration of IMU-based sensing and experimental gait selection.
- Identification of gait coordination and propulsion limitations.
- Collection and analysis of simulation-based experimental data.
- Establishment of a development baseline for further terrain-adaptive locomotion research.

## Technologies Used

- ROS 2 Jazzy
- Gazebo Harmonic
- Python
- Ubuntu Linux
- Windows Subsystem for Linux (WSL)
- URDF
- Xacro
- SDF
- YAML
- Shell scripting
- Git and GitHub

## Installation

Clone the repository:

```bash
git clone https://github.com/FarhanAbrar09/Agro-Spider.git
cd Agro-Spider
```

With ROS 2 Jazzy and the required Gazebo dependencies installed, build the ROS 2 workspace:

```bash
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
```

Additional simulation and gait-execution scripts are available in the `scripts/` directory.

## Research Scope and Limitations

This repository preserves the original Agro-Spider development workspace and experimental evidence.

Some original gait implementations and terrain experiments remain experimental or unsuccessful. Their inclusion does not imply successful validation.

The reported work is simulation-based and does not establish physical agricultural field performance.

Subsequent inverse-kinematics improvements and extended thesis experiments are not included in this repository snapshot.

## Academic Information

**Project Title:** Agro-Spider: Terrain-Adaptive Hexapod with Sensor-Driven Gait

**Author:** Md. Farhan Abrar Ibne Bari

**Supervisor:** Ms. Masrufa Tasnim

**Degree:** Bachelor of Science in Software Engineering

**Department:** Software Engineering

**University:** Daffodil International University

**Year:** 2026

## Future Development

- Improved inverse-kinematics-based gait generation.
- Enhanced supporting-leg coordination.
- Continuous sensor-driven gait adaptation.
- Foot-contact-based terrain adaptation.
- Improved uneven and furrowed terrain traversal.
- Physical hexapod implementation and field validation.

## Acknowledgements

This project acknowledges the support of the academic supervisor, the Department of Software Engineering at Daffodil International University, and the ROS 2 and Gazebo open-source communities.

## Licence

Please refer to the applicable licences within the repository. Academic and public redistribution is subject to the relevant university requirements and third-party software licences.
