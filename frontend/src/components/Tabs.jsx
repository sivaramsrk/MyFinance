import React, { useState } from 'react';

const Tabs = ({ tabs, activeTab, onTabChange }) => {
    return (
        <div className="border-b border-white/20">
            <nav className="-mb-px flex space-x-8" aria-label="Tabs">
                {tabs.map((tab) => (
                    <button
                        key={tab.id}
                        onClick={() => onTabChange(tab.id)}
                        className={`
              whitespace-nowrap py-4 px-1 border-b-2 font-semibold text-lg transition-all
              ${activeTab === tab.id
                                ? 'border-white text-white'
                                : 'border-transparent text-white/60 hover:text-white/80 hover:border-white/30'
                            }
            `}
                    >
                        {tab.label}
                    </button>
                ))}
            </nav>
        </div>
    );
};

export default Tabs;
