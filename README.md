# MFT (Managed File Transfer) Demo System

A demonstration project for secure file transfer between systems using industry-standard protocols and security practices.

## Features

- SFTP/file transfer with security measures
- Automated transfer monitoring
- Transfer logging and tracking
- Security best practices implementation
- Web dashboard for monitoring transfers

## Technologies Used

- **SFTP/SSH**: Secure file transfer protocol with key-based authentication
- **Python**: For monitoring and web dashboard
- **Flask**: Web framework for the dashboard
- **SQLite**: For tracking transfer history
- **Bash**: For automation scripts

## Directory Structure

- `sender/`: Contains outbox and sent directories for file transfers
- `receiver/`: Contains inbox directory for received files
- `scripts/`: Contains all automation scripts
- `config/`: Contains SSH keys and configuration files
- `logs/`: Contains log files and transfer database
- `docs/`: Contains documentation

## Getting Started

See the setup guide in docs for installation and usage instructions.

## Architecture

This project demonstrates the architecture of a professional Managed File Transfer system with proper security controls and monitoring.
