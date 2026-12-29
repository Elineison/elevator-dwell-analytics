# ADR 0001 — Metadata-first dwell detection

Status: accepted for the public portfolio demonstration.

## Context

A public repository should let reviewers inspect the engineering design and reproduce behavior without access to company systems, cameras or customer data.

## Decision

The caller supplies synthetic track IDs, duration, confidence and bounding boxes. ROI is configuration metadata in this demo; the engine does not run a CV model or determine ROI membership. The rule checks dwell time, paused state, duplicate track events and per-camera cooldown. Memory-only state resets on restart.

## Consequences and limits

A deployed system would need authenticated stream ingestion, validated spatial filtering, persistent state, explicit track expiry and retention policies.

## Verification

Run `python -m unittest discover -s tests -v` after installing `requirements-dev.txt`. The suite validates deterministic behavior; it is not a production performance, security or accuracy benchmark.
