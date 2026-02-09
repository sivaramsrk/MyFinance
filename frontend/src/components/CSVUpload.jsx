import React, { useState } from 'react';
import DatePicker from 'react-datepicker';
import 'react-datepicker/dist/react-datepicker.css';
import FileDropzone from './FileDropzone';
import UploadStatus from './UploadStatus';
import { uploadCSV } from '../services/api';

const CSVUpload = () => {
    const [selectedFile, setSelectedFile] = useState(null);
    const [recordDate, setRecordDate] = useState(new Date());
    const [shouldOverride, setShouldOverride] = useState(false);
    const [uploadStatus, setUploadStatus] = useState(null);
    const [isUploading, setIsUploading] = useState(false);

    const handleFileSelect = (file) => {
        setSelectedFile(file);
        setUploadStatus(null);
    };

    const formatDate = (date) => {
        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const day = String(date.getDate()).padStart(2, '0');
        return `${year}-${month}-${day}`;
    };

    const handleUpload = async () => {
        if (!selectedFile || !recordDate) {
            setUploadStatus({
                status: 'error',
                message: 'Please select a file and record date',
            });
            return;
        }

        setIsUploading(true);
        setUploadStatus({
            status: 'loading',
            message: 'Uploading CSV file...',
        });

        const formattedDate = formatDate(recordDate);
        const result = await uploadCSV(selectedFile, formattedDate, shouldOverride ? 1 : 0);

        setIsUploading(false);

        if (result.success) {
            setUploadStatus({
                status: 'success',
                message: 'Upload Successful!',
                details: result.data.message,
            });
            // Reset form
            setSelectedFile(null);
            setShouldOverride(false);
        } else {
            const errorMessage = result.error?.error || 'Upload failed';
            const errorDetails = result.status === 409
                ? `${result.error.existing_records} records already exist for this date. Enable override to replace them.`
                : null;

            setUploadStatus({
                status: 'error',
                message: errorMessage,
                details: errorDetails,
            });
        }
    };

    return (
        <div>
            <div className="mb-6">
                <h2 className="text-2xl font-bold text-gray-800 mb-2">
                    Upload Stock Data
                </h2>
                <p className="text-gray-600">
                    Upload CSV files containing stock technical data
                </p>
            </div>

            <div className="space-y-6">
                {/* File Upload */}
                <div>
                    <label className="block text-sm font-semibold text-gray-800 mb-2">
                        CSV File *
                    </label>
                    <FileDropzone
                        onFileSelect={handleFileSelect}
                        selectedFile={selectedFile}
                    />
                </div>

                {/* Record Date */}
                <div>
                    <label className="block text-sm font-semibold text-gray-800 mb-2">
                        Record Date *
                    </label>
                    <DatePicker
                        selected={recordDate}
                        onChange={(date) => setRecordDate(date)}
                        dateFormat="yyyy-MM-dd"
                        className="w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition-all hover:border-gray-300"
                        placeholderText="Select record date"
                    />
                </div>

                {/* Override Toggle */}
                <div className="flex items-center justify-between p-5 bg-gradient-to-r from-indigo-50 to-purple-50 rounded-xl border border-indigo-100">
                    <div>
                        <label className="text-sm font-semibold text-gray-800">
                            Override Existing Data
                        </label>
                        <p className="text-xs text-gray-500 mt-1">
                            Replace existing records for the selected date
                        </p>
                    </div>
                    <button
                        type="button"
                        onClick={() => setShouldOverride(!shouldOverride)}
                        className={`relative inline-flex h-6 w-11 items-center rounded-full transition-all duration-200 ${shouldOverride ? 'bg-gradient-to-r from-indigo-500 to-purple-600' : 'bg-gray-300'}`}
                    >
                        <span
                            className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${shouldOverride ? 'translate-x-6' : 'translate-x-1'
                                }`}
                        />
                    </button>
                </div>

                {/* Upload Button */}
                <button
                    onClick={handleUpload}
                    disabled={!selectedFile || !recordDate || isUploading}
                    className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white font-bold py-3 px-6 rounded-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed w-full shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
                >
                    {isUploading ? (
                        <span className="flex items-center justify-center">
                            <svg
                                className="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
                                fill="none"
                                viewBox="0 0 24 24"
                            >
                                <circle
                                    className="opacity-25"
                                    cx="12"
                                    cy="12"
                                    r="10"
                                    stroke="currentColor"
                                    strokeWidth="4"
                                />
                                <path
                                    className="opacity-75"
                                    fill="currentColor"
                                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                                />
                            </svg>
                            Uploading...
                        </span>
                    ) : (
                        'Upload CSV'
                    )}
                </button>

                {/* Status Message */}
                {uploadStatus && (
                    <UploadStatus
                        status={uploadStatus.status}
                        message={uploadStatus.message}
                        details={uploadStatus.details}
                    />
                )}
            </div>
        </div>
    );
};

export default CSVUpload;
