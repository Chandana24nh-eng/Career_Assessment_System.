import React, { useState } from 'react';
import Editor from '@monaco-editor/react';

const CodingEditor = ({ initialValue = '', onChange, language = 'python' }) => {
  const [code, setCode] = useState(initialValue);

  const handleEditorChange = (value) => {
    setCode(value);
    if (onChange) onChange(value);
  };

  const languageOptions = [
    { value: 'python', label: 'Python' },
    { value: 'javascript', label: 'JavaScript' },
    { value: 'java', label: 'Java' },
    { value: 'cpp', label: 'C++' }
  ];

  // Map language to Monaco language
  const getMonacoLanguage = (lang) => {
    switch(lang) {
      case 'python': return 'python';
      case 'javascript': return 'javascript';
      case 'java': return 'java';
      case 'cpp': return 'cpp';
      default: return 'python';
    }
  };

  return (
    <div className="coding-editor border rounded-lg overflow-hidden">
      <div className="bg-gray-800 text-white p-2 flex justify-between items-center">
        <select
          value={language}
          onChange={(e) => {/* In a real implementation, this would change the editor language */}}
          className="bg-gray-700 text-white px-2 py-1 rounded"
        >
          {languageOptions.map(option => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
        <div className="text-sm">
          <button className="mr-2 px-2 py-1 bg-gray-600 rounded hover:bg-gray-500">
            Run
          </button>
          <button className="px-2 py-1 bg-blue-600 rounded hover:bg-blue-500">
            Submit
          </button>
        </div>
      </div>
      <Editor
        height="300px"
        language={getMonacoLanguage(language)}
        value={code}
        onChange={handleEditorChange}
        theme="vs-dark"
        options={{
          minimap: { enabled: false },
          fontSize: 14,
          scrollBeyondLastLine: false,
          automaticLayout: true,
          tabSize: 2,
        }}
      />
      <div className="bg-gray-100 p-2 text-xs text-gray-500">
        Tip: Use Ctrl+Space for autocompletion
      </div>
    </div>
  );
};

export default CodingEditor;