#!/bin/bash
#SBATCH --cpus-per-task=8
#SBATCH --time=16:00:00
#SBATCH --output=count_%a.txt
sh count.sh list_$SLURM_ARRAY_TASK_ID.txt
