import React from 'react';

const TabPanel = ({ children, isActive }) => {
    if (!isActive) return null;

    return (
        <div className="py-6">
            {children}
        </div>
    );
};

export default TabPanel;
