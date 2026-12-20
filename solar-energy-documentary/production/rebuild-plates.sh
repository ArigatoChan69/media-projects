#!/bin/bash
set -euo pipefail
mkdir -p /var/tmp/sun blender/plates blender/scenes
SAMPLES=4 bash production/plates.sh transformer station lineup aerial horizon town site street pylons
SAMPLES=5 bash production/plates.sh room phone plug connector house socket adapter pcb shell lid chip board inverter windings farm macro overhead
