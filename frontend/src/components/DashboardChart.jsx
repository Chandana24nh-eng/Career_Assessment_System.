import React from 'react';
import { Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

const DashboardChart = ({ skillData = [] }) => {
  // Handle case where skillData is undefined or null
  const safeSkillData = skillData || [];

  const data = {
    labels: safeSkillData.map(item => item.skill || 'Unknown Skill'),
    datasets: [
      {
        label: 'Proficiency Score',
        data: safeSkillData.map(item => item.proficiency || 0),
        backgroundColor: 'rgba(54, 162, 235, 0.6)',
        borderColor: 'rgba(54, 162, 235, 1)',
        borderWidth: 1,
      },
    ],
  };

  const options = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Skill Proficiency Scores',
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        max: 100,
      },
    },
  };

  // Don't render chart if there's no data
  if (safeSkillData.length === 0) {
    return (
      <div className="dashboard-chart p-4 text-center" style={{ color: '#5E5E61' }}>
        No skill data available for chart
      </div>
    );
  }

  return (
    <div className="dashboard-chart">
      <Bar data={data} options={options} />
    </div>
  );
};

export default DashboardChart;