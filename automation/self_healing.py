import time
import logging
import socket
import subprocess
import os
from netmiko import ConnectHandler, NetmikoTimeoutException, NetmikoAuthenticationException

# Logging Setup
logging.basicConfig(
    filename='network_health.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Device Inventory
DEVICES = [
    {
        'device_type': 'cisco_ios',
        'host': '192.168.231.131', # HQ-Router
        'username': 'admin',
        'password': 'password123',
        'secret': 'enable_secret',
        'global_delay_factor': 2,
    },
    {
        'device_type': 'cisco_ios',
        'host': '192.168.2.2', # VPN-Router
        'username': 'admin',
        'password': 'password123',
        'global_delay_factor': 2,
    },
    {
        'device_type': 'cisco_ios',
        'host': '192.168.10.10', # Services-Router
        'username': 'admin',
        'password': 'password123',
        'global_delay_factor': 2,
    }
]

def check_reachability(host):
    """Checks if a host is reachable using ping."""
    param = '-n' if os.name == 'nt' else '-c'
    wait = '-w' if os.name == 'nt' else '-W'
    timeout = '1000' if os.name == 'nt' else '1'
    try:
        subprocess.check_output(["ping", param, "1", wait, timeout, host], 
                                        stderr=subprocess.STDOUT, 
                                        universal_newlines=True)
        return True
    except:
        return False

def check_vpn_status(device_conn):
    """Checks VPN status based on Crypto Map or Tunnel."""
    try:
        # 1. Check if ISAKMP is active (QM_IDLE)
        output = device_conn.send_command("show crypto isakmp sa")
        if "QM_IDLE" in output:
            return True
            
        # 2. Check if a Tunnel interface exists and is UP (Alternative)
        brief = device_conn.send_command("show ip interface brief")
        if "tunnel" in brief.lower() and "up" in brief.lower():
            return True
            
        # 3. For site-to-site (Lab), consider OK if crypto map is applied to an active interface
        maps = device_conn.send_command("show crypto map")
        # Look for "crypto map" and "interface" in the output (less rigid than CMAP check)
        if "crypto map" in maps.lower() and "interface" in maps.lower():
            return True 
            
        return False
    except:
        return False

def remediate_device(device):
    """Main remediation logic for Cisco Infrastructure."""
    print(f"[*] Analyzing Health: {device['host']}...")
    try:
        conn = ConnectHandler(**device)
        conn.enable()
        
        # 1. Physical Interface Healing (Only heal if IP is assigned)
        output = conn.send_command("show ip interface brief")
        for line in output.splitlines():
            line_parts = line.split()
            if len(line_parts) < 6: continue
            
            iface = line_parts[0]
            ip_addr = line_parts[1]
            status = line.lower()
            
            # Healing ONLY if there's an IP AND it's administratively down
            if "administratively down" in status and ip_addr != "unassigned":
                # Filter noise
                if any(x in iface.upper() for x in ["NVI", "LOOP", "TUNNEL", "VLAN"]):
                    continue
                    
                msg = f">>> REPAIRING: Interface {iface} ({ip_addr}) on {device['host']} was SHUTDOWN."
                print(msg)
                logging.warning(msg)
                conn.send_config_set([f"interface {iface}", "no shutdown"])
        
        # 2. VPN Healing (VPN-Router)
        if device['host'] == '192.168.2.2':
            if not check_vpn_status(conn):
                print(f">>> REPAIRING: VPN Failure on {device['host']}. Resetting Crypto...")
                conn.send_command("clear crypto isakmp")
                conn.send_command("clear crypto sa")

        # 3. DHCP Service Check (Services-Router)
        if device['host'] == '192.168.10.10':
            pools = conn.send_command("show ip dhcp pool")
            if "MANAGEMENT" not in pools:
                print(">>> WARNING: DHCP Pools might be missing on Services-Router.")

        conn.disconnect()
        return True
    except Exception as e:
        print(f"[!] CONNECTION FAILED for {device['host']}. Error: {type(e).__name__}")
        print(f"    Detail: {str(e)[:100]}")
        return False

def monitor_and_heal():
    """Autonomous Network Monitoring Loop"""
    print("\n" + "="*65)
    print("--- AUTONOMOUS NETWORK SELF-HEALER ---")
    print("="*65 + "\n")
    
    while True:
        for device in DEVICES:
            if not check_reachability(device['host']):
                print(f"[!] ALERT: Node {device['host']} is UNREACHABLE!")
            else:
                remediate_device(device)

        print("\n[+] Cycle complete. Monitoring... (Press Ctrl+C to stop)")
        time.sleep(60)

if __name__ == "__main__":
    monitor_and_heal()
