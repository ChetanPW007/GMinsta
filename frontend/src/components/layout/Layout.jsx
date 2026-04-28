import React from 'react';
import Topbar from './Topbar';
import Sidebar from './Sidebar';
import BottomNav from './BottomNav';
import './layout.css';

const Layout = ({ children }) => {
  return (
    <div className="layout-wrapper">
      <Topbar />
      
      <div className="main-content-area">
        <Sidebar />
        
        <main className="content-container animate-fade-in">
          {children}
        </main>
      </div>
      
      <BottomNav />
    </div>
  );
};

export default Layout;
