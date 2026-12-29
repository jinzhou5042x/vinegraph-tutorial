#!/bin/bash
#SBATCH --cpus-per-task=4
#SBATCH --mem=8000M
#SBATCH --time=02:00:00
#SBATCH --array=1-10
vine_worker login.example.edu 9123 --cores 4 --memory 8000
