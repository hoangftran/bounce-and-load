# Bounce & Load

![Bounce & Load](assets/images/bounce-and-load.png)

**Bounce & Load** is a Basketball Performance Decision Support System designed to help athletes monitor readiness, jump performance, and training load in one place. It turns daily personal data into clear trends and actionable performance context. 

## Purpose

The project supports informed training decisions by tracking how recovery, physical performance, and workload change over time. It is intended for personal basketball monitoring rather than clinical diagnosis or automated coaching decisions. 

## What It Tracks

- **Daily readiness:** HRV, sleep duration, body weight, sleep quality, muscle soreness, stress, and motivation. 
- **Jump performance:** Countermovement jump (CMJ) trials, best jump height, consistency, and changes from baseline. 
- **Training load:** Session duration, session RPE, training category, weekly load, ACWR, monotony, and strain. 

## Dashboard Insights

The dashboard presents readiness trends, CMJ performance, training-load history, baseline comparisons, z-scores, percentiles, and weekly review metrics. It highlights patterns that may indicate fatigue, recovery, stable performance, or elevated workload. 

## Data Flow

Daily inputs can be recorded through Apple Shortcuts, stored in Supabase, processed by an analytics service, and viewed through a Streamlit dashboard. The system keeps raw records separate from calculated metrics and visual interpretations. 

## Intended Use

Bounce & Load is built for basketball players who want a simple, personal view of their training and recovery history. It supports reflection and discussion with coaches, but final training decisions remain with the athlete and coaching staff. 