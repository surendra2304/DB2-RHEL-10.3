# DB2 RHEL 10.3

**Status (December 23, 2026):** RHEL 10.3 runs in a CLI-only QEMU/KVM VM. The native IBM Db2 12.1.6.0 server RPMs are installed and signature-verified; `db2inst1` passed a real SQL query after the desktop was removed. OpenSearch 3.10.1 is also installed and running in the same isolated VM. The initial `TESTDB` and other practice databases were subsequently dropped; the learner then created and connected to `COLLEGE`. The learner exported three STUDENTS rows, converted them to NDJSON, recovered OpenSearch admin access, and successfully indexed all three documents and retrieved one matching student by name. The Enterprise Server trial expires March 20, 2027.

```text
Fedora KDE laptop → Virtual Machine Manager → QEMU/KVM → RHEL guest → native Db2 RPMs
```

Virtual Machine Manager is the app you open. QEMU/KVM runs the virtual machine, RHEL is the operating system inside it, and Db2 runs inside RHEL. This setup uses neither Ubuntu nor Docker. It does not create a partition on the laptop SSD.

## 1. What was done on the Fedora laptop

1. Installed QEMU/KVM, libvirt, and Virtual Machine Manager. The VM is named **db2-rhel10** under **QEMU/KVM User session**.
2. Downloaded the official **RHEL 10.3 x86_64 Binary DVD ISO** and verified its SHA-256 against the published checksum. The smaller Boot ISO starts the installer but requires a separate package source. The full DVD contains BaseOS and AppStream, allowing offline OS installation.
3. Created a VM with **2 vCPUs, 4 GiB RAM, and a growable 30 GiB virtual disk**. The virtual disk is a file on Fedora and takes less physical space than its maximum at first. CPU and RAM are used while the VM runs; the disk file stays after shutdown.
4. Booted the VM from the DVD, installed **Minimal Install** to the *virtual disk*, and rebooted the **VM**, not Fedora. The minimal installation has a text login instead of a desktop. The regular guest account has sudo access; direct root login was left disabled.
5. Verified that the VM booted RHEL 10.3 from its installed disk. Retained the DVD as an offline dependency and recovery source. Its BaseOS and AppStream repository metadata was readable in the guest.
6. A GNOME desktop was installed for evaluation and then removed by undoing its DNF transaction (266 packages). The original virtual disk, RHEL users, Db2 and OpenSearch were retained. The VM was configured to boot to `multi-user.target` and uses the built-in serial console rather than a graphical display. A real reboot and guest login were verified.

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
- Started the instance, created `TESTDB`, and verified `VALUES CURRENT SERVER` returned `TESTDB` and `VALUES 1+1` returned `2`. After the CLI-only conversion, the instance was restarted and `VALUES CURRENT DATE` returned December 23, 2026. The learner later cleared the old practice databases and created `COLLEGE`; these are historical test results, not instructions to modify existing data.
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

A successful connection and SQL query were verified, not just a successful DNF command. For a later move to a supported Community Edition version, export schema and table data before trial expiry and test importing them on the target. See [IBM’s data movement options](https://www.ibm.com/docs/en/db2/12.1.x?topic=reference-data-movement-options). This is a local lab; no LAN access is needed. The RHEL DVD is still retained for offline maintenance. The downloaded Db2 installation archive and its detached signature/public key were removed only after installation and testing; obtain the verified official bundle again for a fresh installation. Keep the VM's virtual disk: it holds RHEL and the database files.

## 4. Start and stop it yourself

- **Start the VM:** Open **Virtual Machine Manager**, double-click **db2-rhel10** under **QEMU/KVM User session**, and press **Run** (▶) if it is off. In GRUB choose the normal RHEL entry; the rescue entry is for recovery only. Sign into the RHEL text console with your guest account, not your Red Hat or IBM web account.
- **Open the text console:** In Virtual Machine Manager choose **View → Consoles → Serial 1** if the text console is not shown automatically. Right-click inside the terminal to Copy or Paste. The lab host also has an optional user-local Virtual Machine Manager launcher that maps Ctrl+C (with text selected) to Copy and Ctrl+V to Paste; Ctrl+C with no selection still interrupts guest commands. The Ctrl+Shift bindings are not added. This is a host-side customization, not a Db2 or RHEL setting. Shortcut-handler tests passed, and the updated manager was reopened without stopping the VM. Other installations use their standard console shortcuts.
- **Start Db2 after it has been installed:** Log in as the Db2 instance owner (`sudo -iu db2inst1` if that is the account configured). `db2start` starts the instance when needed. This particular lab also enables a local systemd service, documented below. Use `db2 list db directory` to find the current database name before connecting.
- **Stop Db2 cleanly:** As the instance owner, finish or disconnect active sessions, run `db2 terminate` in your own shell, then run `db2stop`. If other clients are still connected, close them and retry rather than forcing it.
- **Shut down the VM:** From your RHEL administrator account run `sudo poweroff`, or use **Virtual Machine → Shut Down** in Virtual Machine Manager. Closing the console window alone does not shut down the VM. Fedora stays running.

### CLI configuration and service startup

Run these inside the RHEL guest as the regular administrator, not on the Fedora host. On the lab VM, the default target and serial login were configured before removing the GNOME packages:

```bash
sudo systemctl enable --now serial-getty@ttyS0.service
sudo systemctl set-default multi-user.target
sudo grubby --update-kernel=DEFAULT --args='console=ttyS0,115200n8'
systemctl get-default
```

Configure the VM's serial port in Virtual Machine Manager and remove unnecessary graphics devices only after a working serial login is verified. On this lab, the guest was shut down cleanly, the graphics devices were removed from the VM configuration, and the same disk was booted again. A complete VM reinstall is not required to switch from GUI to CLI.

`db2iauto -on db2inst1` set `DB2AUTOSTART=YES` but did not by itself start the instance after a reboot of this VM. A local systemd unit was therefore installed as `/etc/systemd/system/db2inst1.service`:

```ini
[Unit]
Description=IBM Db2 instance db2inst1
After=local-fs.target network.target

[Service]
Type=oneshot
User=db2inst1
WorkingDirectory=/home/db2inst1
RemainAfterExit=yes
ExecStart=/bin/bash -lc 'if pgrep -u db2inst1 -x db2sysc >/dev/null; then exit 0; fi; db2start'
ExecStop=/bin/bash -lc 'db2stop'
TimeoutStartSec=120
TimeoutStopSec=120

[Install]
WantedBy=multi-user.target
```

For this lab, the service was validated and enabled; a service restart started `db2sysc` and a real SQL query succeeded. Its enabled state is verified; fresh automatic start at the next full VM boot should be checked separately. The account's actual primary group is used automatically. Do not force Db2 shutdown while other sessions are active.

```bash
sudo systemd-analyze verify /etc/systemd/system/db2inst1.service
sudo systemctl daemon-reload
sudo systemctl enable --now db2inst1.service
systemctl is-enabled db2inst1.service
systemctl is-active db2inst1.service
```

OpenSearch is enabled separately with `sudo systemctl enable --now opensearch`. It was verified to restart successfully after the CLI-only VM reboot. Neither database requires a graphical desktop.

No credentials, installers, VM images, or database files are stored in this repository.

[Red Hat installation media reference](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/10.0_release_notes/distribution)

## 5. Basic Db2 CLI commands

Commands are run as `db2inst1` inside RHEL. Each `db2` invocation below is from the ordinary Bash prompt, not the interactive `db2 =>` prompt.

```bash
sudo -iu db2inst1
db2 list db directory            # Inspect existing database names
db2 create db COLLEGE             # Run once only if COLLEGE does not exist
db2 connect to COLLEGE
```

`DB` and `DATABASE` are interchangeable in these commands (`create`, `list ... directory`, and `drop`). Database names are normalized to uppercase by Db2, even if `db2 create db "College"` is typed in Bash. Db2 database names are limited to eight characters. Do not confuse the database name with its directory or a database alias.

```bash
db2 "CREATE TABLE STUDENTS (ID INT NOT NULL PRIMARY KEY, NAME VARCHAR(50))"
db2 list tables
db2 describe table STUDENTS
db2 "INSERT INTO STUDENTS VALUES (1, 'Sample Student')"
db2 "SELECT * FROM STUDENTS"
db2 terminate
```

For a primary key, Db2 requires a non-nullable column: omitting `NOT NULL` in this example caused the verified `SQL0542N` error. `TERMINATE` closes the current Db2 CLP connection/session, not the server. `SQL1013N` means the supplied database name or alias is not cataloged; `SQL1057W` means the database directory is empty. Use `directory`, not `directive`.

Alternatively, open interactive mode with `db2 -t`, then type commands and SQL with a trailing semicolon, without the outer `db2` prefix or Bash quoting; exit with `QUIT;` (leave the interactive prompt) or `TERMINATE;` (also close the CLP connection).

| Prompt | What you type |
| --- | --- |
| `[db2inst1@linux ~]$` | Bash commands, such as `mkdir`, or commands prefixed by `db2`. |
| `db2 =>` | Db2 commands or SQL, without the `db2` prefix. |
| `db2 (cont.) =>` | Continuation: finish the current statement with a semicolon. |

If you try `SELECT * FROM COLLEGE;`, Db2 searches for a table named COLLEGE and may return `SQL0204N`. Connect to the COLLEGE database and select from the STUDENTS table instead. The learner successfully inserted and selected three rows from STUDENTS. Numeric values are right-aligned in CLP output; for optional left-aligned display, use `SELECT VARCHAR(ID) AS ID, NAME FROM STUDENTS;`. This changes only the query presentation, not the stored column type or data.

For a mixed-case SQL table or column name, preserve the SQL identifier's double quotes through Bash: `db2 'CREATE TABLE "Students" (ID INT NOT NULL PRIMARY KEY)'`. Unquoted Db2 SQL identifiers fold to uppercase; PostgreSQL folds unquoted SQL identifiers to lowercase. See [Db2 identifiers](https://www.ibm.com/docs/en/db2/12.1.x?topic=elements-identifiers) and [PostgreSQL identifiers](https://www.postgresql.org/docs/current/sql-syntax-lexical.html).

To give a database a second connection name without losing records, use `db2 catalog database COLLEGE as SCHOOL`. This adds an alias, not a physical rename. For a true rename preserving data, use IBM's [db2relocatedb](https://www.ibm.com/docs/en/db2/12.1.x?topic=commands-db2relocatedb-relocate-database) or backup and restore into a new name, and verify the restored copy first. To remove a disposable practice database, disconnect with `db2 terminate`, then `db2 drop database COLLEGE`. **DROP DATABASE permanently deletes its data.**

## 6. Db2 SQL walkthrough: create, insert, and search

Run this inside the RHEL VM as the Db2 instance owner. `SQLDEMO1` is a separate lab database; the commands leave existing databases untouched. Run the create and insert steps only once. To repeat the search later, connect to `SQLDEMO1` and run just the `SELECT`.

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

## 7. OpenSearch on the same RHEL VM

Db2 owns the records. OpenSearch holds a searchable copy. Both run inside the RHEL guest, not on Fedora. Installing OpenSearch does not copy any records by itself.

### Keep exports organized

Export files are ordinary files in the RHEL guest, not tables or indexes. `DEL` means delimited ASCII and uses a CSV-compatible format by default. CSV stands for comma-separated values. An export with a relative filename is written to the current directory; use a designated export directory to avoid clutter.

From Bash as the instance owner:

```bash
mkdir -p ~/db2-exports
db2 -t
```

Then run at the `db2 =>` prompt:

```sql
CONNECT TO COLLEGE;
EXPORT TO /home/db2inst1/db2-exports/students.csv OF DEL
  SELECT ID, NAME FROM STUDENTS ORDER BY ID;
TERMINATE;
```

Back in Bash, check the exported file:

```bash
ls -l ~/db2-exports/students.csv
cat ~/db2-exports/students.csv
less ~/db2-exports/students.csv
```

`cat` prints the contents; with multiple filenames it prints them in order without modifying them. `less` opens a scrollable view; use the arrow keys and press `q` to exit.

`mkdir -p` creates the directory if needed and does not fail just because it exists; `~` is the current user's home. Do not type Bash commands into the Db2 interactive prompt. A temporary export can instead use a securely created directory under `/tmp`.

For OpenSearch, CSV rows need to be converted to its document format. The bulk API accepts newline-delimited JSON (NDJSON): alternating index action and document lines. Use a stable primary key as each document ID so repeated indexing replaces the same document rather than creating duplicates. Exporting does not update OpenSearch automatically; a separate indexing step is required.

For a trusted HTTPS OpenSearch endpoint, use the [Bulk API](https://docs.opensearch.org/latest/api-reference/document-apis/bulk/) with `Content-Type: application/x-ndjson`, inspect the response for per-document errors, then use the [Search API](https://docs.opensearch.org/latest/api-reference/search/) to query the index. Enable and verify TLS and authentication; never hard-code passwords. The supplied script below shows the certificate-pinned procedure for the isolated demo. The lab learner successfully exported three rows and indexed all three, confirmed by the bulk response's `errors: false` and HTTP item statuses of 201.

From Bash as the instance owner, convert the verified two-column CSV into bulk records:

```bash
cd ~/db2-exports
python3 -c 'import csv,json; [print(json.dumps({"index":{"_id":r[0]}}),json.dumps({"id":int(r[0]),"name":r[1]}),sep="\n") for r in csv.reader(open("students.csv"))]' > students.ndjson
cat students.ndjson
curl -k -u admin -H 'Content-Type: application/x-ndjson' --data-binary @students.ndjson 'https://localhost:9200/students/_bulk?refresh=true'
```

This command is only for the isolated loopback lab: `-k` skips certificate verification, whereas `-u admin` prompts for the OpenSearch password. Do not use `-k` outside the trusted local lab. The sample script below verifies TLS instead. OpenSearch uses the primary key as its document ID; the CSV and Db2 table remain unchanged.

A subsequent actual name-filtered search returned one matching document with ID `3`, no timeout, no shard failures, and a measured search time of 75 ms. The name and credentials are omitted here.

Inspect the documents with:

```bash
curl -k -u admin 'https://localhost:9200/students/_search?pretty'
curl -k -u admin 'https://localhost:9200/students/_count?pretty'
```

### Recovering the OpenSearch administrator password

An HTTP 401 / `Unauthorized` means authentication failed, not that the CSV is invalid. The OpenSearch admin account is separate from the RHEL login and Db2 instance owner. The Security plugin stores admin passwords as hashes. For this existing local cluster, resetting the initial installation environment variable would not reset the stored password.

The following recovery was verified with the lab's demo administrator certificate: back up the **live** security configuration with `securityadmin.sh -backup`, generate a new password hash using its interactive `hash.sh`, update only the admin hash in a separate copy of the backed-up `internal_users.yml`, and load that file with `securityadmin.sh -f ... -t internalusers`. Preserve the original backup in a root-only directory. Verify the admin entry and only its hash changed before applying. Do not upload the entire configuration directory or a stale default file. The actual reset returned success, and a password-authenticated HTTPS request returned OpenSearch 3.10.1.

In this demo configuration, `root-ca.pem` is the trusted CA; `esnode.pem` and its private key identify the OpenSearch node; `kirk.pem` and its private key identify the security administrator. Do not disclose passwords, hashes, or private keys. See the official [password reset](https://docs.opensearch.org/latest/security/configuration/passwords/) and [security administration](https://docs.opensearch.org/latest/security/configuration/security-admin/) guides for the exact installed version. Production systems require properly issued certificates, hostname verification, and restricted user roles instead of the demo setup.

### Installation and configuration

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

Before starting the service, set `network.host: 127.0.0.1` and `discovery.type: single-node` in `/etc/opensearch/opensearch.yml`. Remove conflicting bind and initial-cluster settings. Leave the Security plugin enabled. On this 4 GiB lab VM, set both `-Xms512m` and `-Xmx512m` in `/etc/opensearch/jvm.options`; replace the existing heap lines instead of adding duplicates. Set `vm.max_map_count` to at least `262144`. This VM also keeps the setting in `/etc/sysctl.d/90-opensearch-lab.conf` so it persists after reboot.

```bash
sudo sysctl -w vm.max_map_count=262144
sudo systemctl start opensearch
rpm -q opensearch
systemctl is-active opensearch
ss -ltn 'sport = :9200 or sport = :9300'
```

The signed RPM installed as `opensearch-3.10.1-1.x86_64`. The service was active, HTTPS cluster health was green, and ports 9200 and 9300 listened only on the RHEL guest's loopback interface. The service is now enabled at boot, and it was active after the CLI-only conversion and reboot. The vendor demo certificates are for this isolated lab only, not production.

### Copy and search the sample rows

This is a **one-way, manually rerun sample sync**, not replication. It reads only the explicit `SQLDEMO1` export, never a general application database. The [Python script](examples/index_db2_customers.py) refuses any export other than the three fictional rows. It sends JSON to the local `db2-customer-demo` index using each Db2 primary key as the document ID. A rerun replaces the same documents instead of creating duplicates.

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

**Verified result:** three Db2 rows became three index documents. Searching for `Ananya` returned only customer `1`, `Ananya Rao`. The [Db2 CLP script](sql/demo.clp) provides the SQL example separately; no IBM binaries, passwords, or private data are included.
