#!/bin/bash
cd /home/user/webapp-streamlit
exec python3 -m streamlit run financial_dashboard_v7.py --server.port 8501 --server.address 0.0.0.0 --server.headless true
