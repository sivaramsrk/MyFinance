import React from 'react';

const UploadStatus = ({ status, message, details }) => {
    if (!status) return null;

    const styles = {
        success: 'bg-gradient-to-r from-green-50 to-emerald-50 border-2 border-green-200 text-green-800',
        error: 'bg-gradient-to-r from-red-50 to-pink-50 border-2 border-red-200 text-red-800',
        loading: 'bg-gradient-to-r from-blue-50 to-indigo-50 border-2 border-blue-200 text-blue-800',
    };

    const iconColors = {
        success: 'text-green-600',
        error: 'text-red-600',
        loading: 'text-blue-600',
    };

    const statusConfig = {
        success: {
            icon: (
                <svg className={`w-6 h-6 ${iconColors[status]}`} fill="currentColor" viewBox="0 0 20 20">
                    <path
                        fillRule="evenodd"
                        d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                        clipRule="evenodd"
                    />
                </svg>
            ),
        },
        error: {
            icon: (
                <svg className={`w-6 h-6 ${iconColors[status]}`} fill="currentColor" viewBox="0 0 20 20">
                    <path
                        fillRule="evenodd"
                        d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                        clipRule="evenodd"
                    />
                </svg>
            ),
        },
        loading: {
            icon: (
                <svg className={`animate-spin w-6 h-6 ${iconColors[status]}`} fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                    <path
                        className="opacity-75"
                        fill="currentColor"
                        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                    />
                </svg>
            ),
        },
    };

    const config = statusConfig[status];

    return (
        <div className={`rounded-xl p-5 ${styles[status]} shadow-md`}>
            <div className="flex items-start">
                <div className="flex-shrink-0">{config.icon}</div>
                <div className="ml-3 flex-1">
                    <p className="font-bold text-lg">{message}</p>
                    {details && <p className="text-sm mt-2 opacity-90">{details}</p>}
                </div>
            </div>
        </div>
    );
};

export default UploadStatus;
