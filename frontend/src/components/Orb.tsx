'use client';
import React from 'react';
import styles from './Orb.module.css';

interface OrbProps {
  state: 'idle' | 'listening' | 'thinking' | 'speaking';
}

const Orb: React.FC<OrbProps> = ({ state }) => {
  return (
    <div className={`${styles.container} ${styles[state]}`}>
      <div className={styles.orb}></div>
      <div className={styles.glow}></div>
    </div>
  );
};

export default Orb;
