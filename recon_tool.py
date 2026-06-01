import subprocess
import requests
import json

def get_subdomains(domain):
    print(f"[*] Fase 1: Mencari subdomain untuk {domain} via crt.sh...")
    url = f"https://crt.sh/?q=%25.{domain}&output=json"
    subdomains = set()     
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            for entry in data:
                name = entry['name_value']
                
                if not name.startswith("*"):
                    subdomains.add(name)
                    
        print(f"[+] Boom! Ditemukan {len(subdomains)} subdomain unik.")
        return list(subdomains)
    except Exception as e:
        print(f"[-] Gagal mengambil subdomain: {e}")
        return []

def run_nmap(target):
    print(f"[*] Fase 2: Menjalankan Nmap untuk {target}...")
    
    command = ["nmap", "-F", target]
    
    try:
        result = subprocess.run(command, capture_output=True, text=True)
        return result.stdout
    except FileNotFoundError:
        return "[-] Error: Nmap belum terinstall atau tidak terbaca sistem."
    except Exception as e:
        return f"[-] Error saat scanning: {e}"

def main():
    print("=== AUTOMATED RECONNAISSANCE TOOL ===")
    target_domain = input("Masukkan domain target (contoh: maranatha.edu): ")
    
    
    found_subdomains = get_subdomains(target_domain)
    
    
    filename = f"recon_report_{target_domain}.txt"
    with open(filename, "w") as f:
        f.write(f"=== RECONNAISSANCE REPORT: {target_domain} ===\n\n")
        
        
        if not found_subdomains:
            print("[!] API Subdomain sedang bermasalah/kosong. Mengalihkan scan langsung ke domain utama...")
            f.write("Tidak ada subdomain ditemukan (atau API limit). Scan dialihkan ke domain utama.\n")
            
            hasil_scan = run_nmap(target_domain)
            f.write(f"\n--- Scan Target Utama: {target_domain} ---\n")
            f.write(hasil_scan)
        else:
            
            f.write(f"Ditemukan {len(found_subdomains)} subdomain:\n")
            for sub in found_subdomains:
                f.write(f"- {sub}\n")
            
            f.write("\n=== HASIL PORT SCANNING ===\n")
            print("[!] Note: Mencoba melakukan scan pada subdomain yang ditemukan.")
            
          
            for sub in found_subdomains[:2]:
                hasil_scan = run_nmap(sub)
                f.write(f"\n--- Scan Target: {sub} ---\n")
                f.write(hasil_scan)
                
    print(f"\n[+] Mantap! Semua proses selesai. Cek hasilnya di file: {filename}")
if __name__ == "__main__":
    main()