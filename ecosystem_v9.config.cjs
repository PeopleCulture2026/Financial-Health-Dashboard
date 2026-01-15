module.exports = {
  apps: [
    {
      name: 'financial-dashboard-v9',
      script: './start_v9.sh',
      cwd: '/home/user/webapp-streamlit',
      interpreter: 'bash',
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
