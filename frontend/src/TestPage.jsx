import React from 'react';

const TestPage = () => {
  return (
    <div className="glass-card p-8 max-w-md mx-auto mt-12">
      <h1 className="text-3xl font-bold mb-4 text-center">Frontend Test</h1>
      <p className="text-center mb-6">If you can see this styled content, the frontend is working correctly!</p>
      <div className="bg-blue-500/20 p-4 rounded-lg">
        <p className="text-center">This should have a blue background with transparency</p>
      </div>
    </div>
  );
};

export default TestPage;