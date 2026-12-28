#!/bin/bash
#PBS -l select=1
#PBS -l walltime=15:00
#PBS -W group_list=gt81
#PBS -q lecture-g
#PBS -j oe

# Compare pathtracer (serial) and pathtracer_omp (OpenMP, scanning OMP_NUM_THREADS).
# Results go to $CSV, one line per run.
# Parameters can be overridden with environment variables, e.g.
#   qsub -v SPP=128,REPS=5 compare.sh

cd "${PBS_O_WORKDIR:-.}"

W=${W:-512}
H=${H:-512}
SPP=${SPP:-256}
DEPTH=${DEPTH:-10}
SEED=${SEED:-42}
REPS=${REPS:-5}
CSV=${CSV:-compare.csv}
NCORES=$(nproc)
THREADS="1 2 4 8 16 32 64 72 128 256"

export OMP_PROC_BIND=close
export OMP_PLACES=cores

TMP=compare_tmp.ppm
ARGS="--width $W --height $H --spp $SPP --max-depth $DEPTH --seed $SEED --output $TMP"

echo "# host=$(hostname) nproc=$NCORES W=$W H=$H spp=$SPP depth=$DEPTH seed=$SEED"
echo "program,threads,rep,render_ms,checksum" > "$CSV"

run() {  # run <program> <threads> <rep>
  out=$(OMP_NUM_THREADS=$2 ./$1 $ARGS)
  ms=$(echo "$out" | awk '$1 == "render_ms" {print $2}')
  cs=$(echo "$out" | awk '$1 == "checksum" {print $2}')
  echo "$1,$2,$3,$ms,$cs" | tee -a "$CSV"
}

for r in $(seq 1 $REPS); do
  run pathtracer 1 $r
done

for t in $THREADS; do
  for r in $(seq 1 $REPS); do
    run pathtracer_omp $t $r
  done
done

rm -f "$TMP"
