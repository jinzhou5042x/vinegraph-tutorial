#!/bin/bash
#SBATCH --time=08:00:00
#SBATCH --cpus-per-task=2 --mem=4000M
python3 count_colors.py
