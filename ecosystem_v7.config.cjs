module.exports = {
  apps: [
    {
      name: 'financial-dashboard-v7',
      script: '/home/user/webapp-streamlit/start_v7.sh',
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
