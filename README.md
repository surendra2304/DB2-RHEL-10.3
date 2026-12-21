# DB2 RHEL 10.3

**Status:** RHEL 10.3 is running and the native IBM Db2 12.1.6.0 server RPMs are installed and signature-verified. The `db2inst1` instance is running, and `TESTDB` passed a real connection and SQL test. This installation uses the included Enterprise Server trial, which expires March 20, 2027.

```text
Fedora KDE laptop → Virtual Machine Manager → QEMU/KVM → RHEL guest → native Db2 RPMs
```

Virtual Machine Manager is the app you open. QEMU/KVM runs the virtual machine, RHEL is the operating system inside it, and Db2 runs inside RHEL. This setup uses neither Ubuntu nor Docker. It does not create a partition on the laptop SSD.

## 1. What was done on the Fedora laptop

1. Installed QEMU/KVM, libvirt, and Virtual Machine Manager. The VM is named **db2-rhel10** under **QEMU/KVM User session**.
2. Downloaded the official **RHEL 10.3 x86_64 Binary DVD ISO** and verified its SHA-256 against the published checksum. The smaller Boot ISO starts the installer but requires a separate package source. The full DVD contains BaseOS and AppStream, allowing offline OS installation.
3. Created a VM with **2 vCPUs, 4 GiB RAM, and a growable 30 GiB virtual disk**. The virtual disk is a file on Fedora and takes less physical space than its maximum at first. CPU and RAM are used while the VM runs; the disk file stays after shutdown.
4. Booted the VM from the DVD, installed **Minimal Install** to the *virtual disk*, and rebooted the **VM**, not Fedora. The minimal installation has a text login instead of a desktop. The regular guest account has sudo access; direct root login was left disabled.
5. Verified that the VM booted RHEL 10.3 from its installed disk. Retained the DVD temporarily as an offline dependency source. Its BaseOS and AppStream repository metadata was readable in the guest.

For a fresh setup, use **Create a new virtual machine → Local install media** in Virtual Machine Manager, select the Binary DVD, assign the resources above, and install to the VM's virtual disk only. Create an administrator user during installation. After installing, boot from the virtual disk and run `cat /etc/redhat-release` in the guest to confirm the OS.

## 2. Download and verify the official RPMs

1. In [IBM Fix Central](https://www.ibm.com/support/fixcentral/), find **DB2-linuxx64-ese_rpms-12.1.6.0-FP000** for Db2 12.1 on Linux x86_64. Complete IBMid sign-in on IBM's site. Do not use a client-only, HA, or third-party bundle.
2. Confirm the exact Db2 build supports the exact guest OS in [IBM's system requirements](https://www.ibm.com/support/pages/system-requirements-ibm-db2-linux-unix-and-windows). Confirm the appropriate license before proceeding. RPM is a packaging format, not an edition; the server RPM filename alone does not establish Community Edition entitlement.
3. Verify the archive against IBM's checksum, if provided. Extract it and select the matching **x86_64** packages for the supported RHEL major version. Transfer only the selected packages into the guest. Verify the RPM signatures using the official IBM signing key and instructions. Do not disable signature checks.

## 3. Install and test inside RHEL

Verified on this VM:

- IBM’s archive signature passed using the Fix Central public key and detached signature. Both `.el10` RPMs passed IBM package signature checks.
- DNF installed `db2-common-12.1.6.s2612041456.el10-1-1.x86_64` and `db2-ese-12.1.6.s2612041456.el10-1-1.x86_64`. Signed RHEL dependencies came from the attached Binary DVD.
- `db2ls` confirmed version **12.1.6.0** at `/opt/ibm/db2/V12.1.6_ese_s2612041456`. `db2licm -l` identified the included license as Enterprise Server Edition **Trial**. Confirm your license before using the instance.

- Created the `db2inst1` instance with `db2icrt` and the dedicated fenced user `db2fenc1`. `db2level` confirmed 12.1.6.0, special 98002, Fix Pack 0.
- Started the instance, created `TESTDB`, and verified `VALUES CURRENT SERVER` returned `TESTDB` and `VALUES 1+1` returned `2`.
- For this lab, SQL is run from inside the guest; no Db2 port forwarding to Fedora or the LAN was configured.

Follow [IBM's RPM guide](https://www.ibm.com/docs/en/db2/12.1.x?topic=methods-installing-db2-using-rpm-packages-linux) and [fresh installation procedure](https://www.ibm.com/docs/en/db2/12.1.x?topic=linux-rpm-fresh-installation) for the exact build. Install the verified **db2-common** RPM first, then the verified **db2-ese** server RPM, using DNF in the guest. If using the attached DVD for dependencies, configure its BaseOS and AppStream as local repositories and keep signature verification enabled. Do not install these RPMs on the Fedora host.

For the default regular install, follow IBM's instance-creation instructions using the installed `db2icrt`. Set up the instance owner and fenced account as required, and confirm the license with `db2licm -l`. Verify the installed build with `db2level`.

From the instance owner's login shell, once the instance exists:

```bash
db2start
db2 create database TESTDB    # Once, only if TESTDB does not already exist
db2 connect to TESTDB
db2 "VALUES CURRENT SERVER"  # Expect TESTDB
db2 terminate
```

A successful connection and SQL query were verified, not just a successful DNF command. For a later move to a supported Community Edition version, export schema and table data before trial expiry and test importing them on the target. See [IBM’s data movement options](https://www.ibm.com/docs/en/db2/12.1.x?topic=reference-data-movement-options). This is a local lab; no LAN access is needed. Once dependencies and verification are complete, unmount and eject the DVD before removing the downloaded ISO. Keep the virtual disk: it holds RHEL and the database files.

## 4. Start and stop it yourself

- **Start the VM:** Open **Virtual Machine Manager**, double-click **db2-rhel10** under **QEMU/KVM User session**, and press **Run** (▶) if it is off. Sign into the RHEL text console with your guest account, not your Red Hat or IBM web account.
- **Start Db2 after it has been installed:** Log in as the Db2 instance owner (`sudo -iu db2inst1` if that is the account configured), then run `db2start`. Use `db2 connect to TESTDB` to connect to the lab database.
- **Stop Db2 cleanly:** As the instance owner, finish or disconnect active sessions, run `db2 terminate` in your own shell, then run `db2stop`. If other clients are still connected, close them and retry rather than forcing it.
- **Shut down the VM:** From your RHEL administrator account run `sudo poweroff`, or use **Virtual Machine → Shut Down** in Virtual Machine Manager. Closing the console window alone does not shut down the VM. Fedora stays running.

No credentials, installers, VM images, or database files are stored in this repository.

[Red Hat installation media reference](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/10.0_release_notes/distribution)

## 5. Db2 SQL walkthrough: create, insert, and search

Run this inside the RHEL VM as the Db2 instance owner. `SQLDEMO1` is a separate lab database; the commands leave `TESTDB` untouched. Run the create and insert steps only once. To repeat the search later, connect to `SQLDEMO1` and run just the `SELECT`.

```bash
sudo -iu db2inst1
. "$HOME/sqllib/db2profile"
db2start                         # Skip if the instance is already running
db2 create database SQLDEMO1
db2 connect to SQLDEMO1
```

Create a table and insert three fictional customers:

```bash
db2 "CREATE TABLE DEMO_CUSTOMERS (
  CUSTOMER_ID INTEGER NOT NULL PRIMARY KEY,
  CUSTOMER_NAME VARCHAR(80) NOT NULL
)"

db2 "INSERT INTO DEMO_CUSTOMERS (CUSTOMER_ID, CUSTOMER_NAME) VALUES
  (1, 'Ananya Rao'),
  (2, 'Arjun Patel'),
  (3, 'Meera Shah')"
```

Use `LIKE 'A%'` to match names beginning with `A`. The `%` matches any number of characters after it.

```bash
db2 "SELECT CUSTOMER_ID, CUSTOMER_NAME
     FROM DEMO_CUSTOMERS
     WHERE CUSTOMER_NAME LIKE 'A%'
     ORDER BY CUSTOMER_ID"

db2 "SELECT COUNT(*) AS TOTAL_ROWS FROM DEMO_CUSTOMERS"
db2 terminate
```

**Verified on Db2 12.1.6.0 in the RHEL guest:**

| CUSTOMER_ID | CUSTOMER_NAME |
| ---: | --- |
| 1 | Ananya Rao |
| 2 | Arjun Patel |

The table contained three rows. Meera Shah was not returned by the prefix filter.

Reference: [IBM Db2 CREATE DATABASE](https://www.ibm.com/docs/en/db2/12.1.x?topic=commands-create-database).

## 6. OpenSearch on the same RHEL VM

Db2 owns the records. OpenSearch holds a searchable copy. Both run inside the RHEL guest, not on Fedora. Installing OpenSearch does not copy any records by itself.

**Install and configure.** Inside RHEL, download the official OpenSearch 3.10.1 Linux x64 RPM and release key from the [OpenSearch RPM guide](https://docs.opensearch.org/latest/install-and-configure/install-opensearch/rpm/). Verify the release key against the project's published fingerprint before importing it. Verify the RPM signature before installing. The local lab used the vendor's demo TLS and Security plugin configuration, a strong separate OpenSearch admin password, and no host or LAN forwards.

```bash
sudo rpm --import ./opensearch-release.pgp
sudo rpmkeys --checksig --verbose ./opensearch-3.10.1-linux-x64.rpm
read -rsp 'New OpenSearch admin password: ' OS_ADMIN_PASSWORD
printf '\n'
printf '%s' "$OS_ADMIN_PASSWORD" | sudo bash -c '
  IFS= read -r OPENSEARCH_INITIAL_ADMIN_PASSWORD || true
  test -n "$OPENSEARCH_INITIAL_ADMIN_PASSWORD" || exit 1
  export OPENSEARCH_INITIAL_ADMIN_PASSWORD
  dnf --setopt=localpkg_gpgcheck=1 install "$1" </dev/tty
' _ "$PWD/opensearch-3.10.1-linux-x64.rpm"
unset OS_ADMIN_PASSWORD
```

Before starting the service, set `network.host: 127.0.0.1` and `discovery.type: single-node` in `/etc/opensearch/opensearch.yml`. Remove conflicting bind and initial-cluster settings. Leave the Security plugin enabled. On this 4 GiB lab VM, set both `-Xms512m` and `-Xmx512m` in `/etc/opensearch/jvm.options`; replace the existing heap lines instead of adding duplicates. Set `vm.max_map_count` to at least `262144`.

```bash
sudo sysctl -w vm.max_map_count=262144
sudo systemctl start opensearch
rpm -q opensearch
systemctl is-active opensearch
ss -ltn 'sport = :9200 or sport = :9300'
```

The signed RPM installed as `opensearch-3.10.1-1.x86_64`. The service was active, HTTPS cluster health was green, and ports 9200 and 9300 listened only on the RHEL guest's loopback interface. Start the service manually after reboot. The vendor demo certificates are for this isolated lab only, not production.

### Copy and search the sample rows

This is a **one-way, manually rerun sample sync**, not replication. It never reads `TESTDB`. The [Python script](examples/index_db2_customers.py) refuses any export other than the three fictional rows. It sends JSON to the local `db2-customer-demo` index using each Db2 primary key as the document ID. A rerun replaces the same documents instead of creating duplicates.

1. Log into RHEL. Start Db2 and OpenSearch if they are stopped.
2. Copy the example script from this repository into the guest, and export the sample data with the Db2 command-line client:

   ```bash
   export_dir=$(mktemp -d)
   sudo chown db2inst1 "$export_dir"
   sudo -H -u db2inst1 bash -c '
     set -e
     cd "$HOME"
     . "$HOME/sqllib/db2profile"
     db2 connect to SQLDEMO1
     db2 "EXPORT TO $1/customers.del OF DEL SELECT CUSTOMER_ID, CUSTOMER_NAME FROM DEMO_CUSTOMERS ORDER BY CUSTOMER_ID"
     db2 terminate
   ' bash "$export_dir"
   ```

3. Use the trusted HTTP leaf certificate and CA from the installed OpenSearch configuration. Check the options for your setup; if a filename is relative, resolve it under `/etc/opensearch`:

   ```bash
   sudo grep -E '^plugins.security.ssl.http.pem(cert|trustedcas)_filepath:' /etc/opensearch/opensearch.yml
   ```

   Run the script with the installed paths in place of the two certificate placeholders. It prompts for the **OpenSearch** admin password without echoing it. It verifies the CA and exact leaf before sending credentials, which also handles a lab certificate with no localhost hostname.

   ```bash
   sudo python3 examples/index_db2_customers.py "$export_dir/customers.del" \
     /etc/opensearch/HTTP-LEAF.pem /etc/opensearch/HTTP-CA.pem
   ```

**Expected integration result:** three Db2 rows become three index documents. Searching for `Ananya` should return only customer `1`, `Ananya Rao`. The installer and Db2 SQL walkthrough were verified in the VM; the combined live import is not yet verified. The [Db2 CLP script](sql/demo.clp) provides the SQL example separately; no IBM binaries, passwords, or private data are included.
