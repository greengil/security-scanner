import socket
import argparse
import logging
import sys
from datetime import datetime

# Common port services
COMMON_PORTS = {
    21: 'FTP', 22: 'SSH', 23: 'Telnet', 25: 'SMTP', 53: 'DNS',
    80: 'HTTP', 110: 'POP3', 143: 'IMAP', 443: 'HTTPS',
    445: 'SMB', 3306: 'MySQL', 3389: 'RDP', 5432: 'PostgreSQL',
    5900: 'VNC', 8080: 'HTTP-Proxy'
}

logger = logging.getLogger(__name__)


def setup_logging(level=logging.INFO, log_file=None):
    """Configure logging level and optional file output."""
    fmt = "%(asctime)s | %(levelname)-8s | %(message)s"
    datefmt = "%Y-%m-%d %H:%M:%S"
    handlers = [logging.StreamHandler(sys.stdout)]
    if log_file:
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))
    logging.basicConfig(
        level=level,
        format=fmt,
        datefmt=datefmt,
        handlers=handlers,
        force=True,
    )


def scan_port(target, port):
    """Scan a single port"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex((target, port))
        sock.close()
        return result == 0
    except OSError as e:
        logger.debug("Port %s: %s", port, e)
        return False

def main():
    parser = argparse.ArgumentParser(description='Simple Port Scanner')
    parser.add_argument('target', help='Target IP or hostname')
    parser.add_argument('--start', type=int, default=1, help='Start port (default: 1)')
    parser.add_argument('--end', type=int, default=1024, help='End port (default: 1024)')
    parser.add_argument(
        '--log-level',
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Logging level (default: INFO)',
    )
    parser.add_argument('--log-file', help='Optional file to write logs to')
    args = parser.parse_args()

    level = getattr(logging, args.log_level.upper())
    setup_logging(level=level, log_file=args.log_file)

    logger.info("=" * 50)
    logger.info("Port Scanner")
    logger.info("=" * 50)
    logger.info("Target: %s", args.target)
    logger.info("Port range: %s-%s", args.start, args.end)
    logger.info("Started: %s", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    logger.info("=" * 50)

    try:
        target_ip = socket.gethostbyname(args.target)
        logger.info("Resolved %s -> %s", args.target, target_ip)
        logger.info("Scanning %s...", target_ip)

        open_ports = []

        for port in range(args.start, args.end + 1):
            if scan_port(target_ip, port):
                service = COMMON_PORTS.get(port, 'Unknown')
                logger.info("Port %s OPEN - %s", port, service)
                open_ports.append(port)
            if port % 100 == 0:
                logger.debug("Progress: scanned %s/%s ports", port, args.end)
                print(f"Progress: Scanned {port}/{args.end} ports...", end='\r')

        logger.info("=" * 50)
        logger.info("Scan complete - %s open port(s) found", len(open_ports))
        if open_ports:
            logger.info("Open ports: %s", ", ".join(map(str, open_ports)))
        logger.info("=" * 50)

    except KeyboardInterrupt:
        logger.warning("Scan interrupted by user")
        sys.exit(0)
    except socket.gaierror:
        logger.error("Could not resolve hostname: %s", args.target)
        sys.exit(1)
    except Exception as e:
        logger.exception("Error: %s", e)
        sys.exit(1)

if __name__ == "__main__":
    main()