#!/bin/bash
#PBS -l select=1
#PBS -l walltime=5:00
#PBS -W group_list=gt81
#PBS -q lecture-mig
#PBS -j oe

cd $PBS_O_WORKDIR
./pathtracer --width 512 --height 512 --spp 1024 --max-depth 10 --seed 42 --output image.ppm