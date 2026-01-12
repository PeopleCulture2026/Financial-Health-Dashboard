module.exports = {
  apps: [
    {
      name: 'financial-dashboard-v6',
      script: 'streamlit',
      args: 'run financial_dashboard_v6.py --server.port 8501 --server.address 0.0.0.0 --server.headless true',
      cwd: '/home/user/webapp-streamlit',
      env: {
        NODE_ENV: 'production',
        PORT: 8501
      },
      watch: false,
      instances: 1,
      exec_mode: 'fork',
      autorestart: true,
      max_restarts: 5
    }
  ]
}
