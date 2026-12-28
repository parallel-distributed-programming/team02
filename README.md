# Team02

## Execution

### Setup at class environment

Please clone this repository to class environment.
```
mount-miyabi

# for example
mkdir -p ~/miyabi/notebooks/pd/project/
cd ~/miyabi/notebooks/pd/project/

# clone this repo
git clone git@github.com:parallel-distributed-programming/team02.git

# set git config
cd team02
git config --local user.email "you@example.com"
git config --local user.name "Your Name"
```

### ssh to miyabi

execute following commands at terminal of class environment.
```
ssh miyabig
cd /work/gt81/share/home/t81xxx/notebooks/pd/project/team02 # fill your id for t81xxx
module purge && module load nvidia/25.9 cuda/12.9 && PATH=/work/gt81/share/env/llvm/bin:$PATH
```

### Running

baseline version:
```
# build
cd code
clang++ -O3 -Wall -std=c++17 pathtracer.cc -o pathtracer

# run
qsub run_pathtracer.sh

#check progress
qstat
```

openmp version:
```
# build
cd code
clang++ -O3 -Wall -std=c++17 -fopenmp pathtracer_omp.cc -o pathtracer_omp

# run
qsub run_pathtracer_omp.sh

#check progress
qstat
```

taulecでpythonを実行。pythonは可視化に使用する想定。  
taulecの環境にはuvが入っており、以下のコマンドでmatplotlibが使える。  
miyabiでmatplotlibを使用する方法は不明。
```
uv run --with matplotlib python plot_compare.py compare.csv
```
