import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';

const FileDropzone = ({ onFileSelect, selectedFile }) => {
    const onDrop = useCallback((acceptedFiles) => {
        if (acceptedFiles && acceptedFiles.length > 0) {
            const file = acceptedFiles[0];
            if (file.type === 'text/csv' || file.name.endsWith('.csv')) {
                onFileSelect(file);
            } else {
                alert('Please upload a CSV file');
            }
        }
    }, [onFileSelect]);

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            'text/csv': ['.csv'],
        },
        multiple: false,
    });

    return (
        <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-all ${isDragActive
                    ? 'border-indigo-500 bg-indigo-50 scale-105'
                    : selectedFile
                        ? 'border-green-500 bg-green-50'
                        : 'border-gray-300 hover:border-indigo-400 hover:bg-indigo-50/30 hover:scale-102'
                }`}
        >
            <input {...getInputProps()} />
            <div className="flex flex-col items-center space-y-3">
                <svg
                    className={`w-16 h-16 ${selectedFile ? 'text-green-500' : 'text-indigo-400'
                        }`}
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                >
                    <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                    />
                </svg>
                {selectedFile ? (
                    <div className="text-center">
                        <p className="text-green-600 font-bold text-lg">{selectedFile.name}</p>
                        <p className="text-sm text-gray-500 mt-1">
                            {(selectedFile.size / 1024).toFixed(2)} KB
                        </p>
                    </div>
                ) : (
                    <div className="text-center">
                        <p className="text-gray-700 font-semibold text-lg">
                            {isDragActive
                                ? 'Drop the CSV file here'
                                : 'Drag & drop a CSV file here'}
                        </p>
                        <p className="text-sm text-gray-500 mt-2">or click to browse • CSV files only</p>
                    </div>
                )}
            </div>
        </div>
    );
};

export default FileDropzone;
