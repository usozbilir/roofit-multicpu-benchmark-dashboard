# ROOT/RooFit Multi-CPU Benchmark Dashboard

This repository contains the source code for the Streamlit web application designed to analyze and visualize the results of the ROOT/RooFit Multi-CPU benchmark test.

The dashboard aggregates user-submitted benchmark data to compare the scaling performance of RooFit fitting operations across various CPU architectures and operating systems.

## Important Links

* **Live Dashboard:** https://roofit-multicpu-benchmark-dashboard.streamlit.app/
* **Benchmark Script Repository:** https://github.com/usozbilir/roofit-multicpu-benchmark
* **Data Submission Form:** https://forms.gle/oQj2ZYDmNQt9EGRs8

## How to Participate

To contribute to this performance study, please follow these steps:

1.  **Run the Benchmark:** Download and run the Python script provided in the [Benchmark Script Repository](https://github.com/usozbilir/roofit-multicpu-benchmark).
2.  **Compress Results:** The script generates a `results` directory. Compress this directory into a `.zip` file.
3.  **Submit Data:** Upload the zipped file using the [Data Submission Form](https://forms.gle/oQj2ZYDmNQt9EGRs8).
4.  **View Results:** Visit the [Live Dashboard](https://roofit-multicpu-benchmark-dashboard.streamlit.app/) to see how your hardware compares with others. The dashboard updates automatically to include new submissions.

## Data Privacy

The uploaded benchmark data is processed securely. Personal information such as usernames and machine names are automatically removed during the data processing stage. Only hardware specifications (CPU model, core count) and performance metrics (wall time, speedup) are displayed on the public dashboard.
"""
