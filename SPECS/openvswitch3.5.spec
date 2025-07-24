# Copyright (C) 2009, 2010, 2013, 2014 Nicira Networks, Inc.
#
# Copying and distribution of this file, with or without modification,
# are permitted in any medium without royalty provided the copyright
# notice and this notice are preserved.  This file is offered as-is,
# without warranty of any kind.
#
# If tests have to be skipped while building, specify the '--without check'
# option. For example:
# rpmbuild -bb --without check rhel/openvswitch-fedora.spec

# This defines the base package name's version.

%define pkgname openvswitch3.5


%if 0%{?commit:1}
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%endif

# Enable PIE, bz#955181
%global _hardened_build 1

# RHEL-7 doesn't define _rundir macro yet
# Fedora 15 onwards uses /run as _rundir
%if 0%{!?_rundir:1}
%define _rundir /run
%endif

%global rpm_supports_sysysers_m    %(rpm --version | awk -e '{print ($3 > 4.20)}')

# FIXME Test "STP - flush the fdb and mdb when topology changed" fails on s390x
# FIXME 2 tests fails on ppc64le. They will be hopefully fixed before official 2.11
%ifarch %{ix86} x86_64 aarch64
%bcond_without check
%else
%bcond_with check
%endif
# option to run kernel datapath tests, requires building as root!
%bcond_with check_datapath_kernel
# option to build with libcap-ng, needed for running OVS as regular user
%bcond_without libcapng
# option to build with ipsec support
%bcond_without ipsec

# Build python2 (that provides python) and python3 subpackages on Fedora
# Build only python3 (that provides python) subpackage on RHEL8
# Build only python subpackage on RHEL7
%if 0%{?rhel} > 7 || 0%{?fedora}
# On RHEL8 Sphinx is included in buildroot
%global external_sphinx 1
%else
# Don't use external sphinx (RHV doesn't have optional repositories enabled)
%global external_sphinx 0
%endif

Name: %{pkgname}
Summary: Open vSwitch
Group: System Environment/Daemons daemon/database/utilities
URL: http://www.openvswitch.org/
Version: 3.5.1
Release: 43%{?dist}

# Nearly all of openvswitch is ASL 2.0.  The bugtool is LGPLv2+, and the
# lib/sflow*.[ch] files are SISSL
# datapath/ is GPLv2 (although not built into any of the binary packages)
License: ASL 2.0 and LGPLv2+ and SISSL

%define dpdkver 24.11
%define dpdkdir dpdk
%define dpdksver %(echo %{dpdkver} | cut -d. -f-2)
# NOTE: DPDK does not currently build for s390x
# DPDK on aarch64 is not stable enough to be enabled in FDP
%if 0%{?rhel} > 7 || 0%{?fedora}
%define dpdkarches x86_64 ppc64le
%else
%define dpdkarches
%endif

%define ovsver 3.5.0
%if 0%{?commit:1}
Source: https://github.com/openvswitch/ovs/archive/%{commit}.tar.gz#/openvswitch-%{commit}.tar.gz
%else
Source: https://github.com/openvswitch/ovs/archive/v%{ovsver}.tar.gz#/openvswitch-%{ovsver}.tar.gz
%endif
Source2: openvswitch.sysusers
Source3: openvswitch-hugetlbfs.sysusers
Source10: https://fast.dpdk.org/rel/dpdk-%{dpdkver}.tar.xz

%define docutilsver 0.12
%define pygmentsver 1.4
%define sphinxver   1.2.3
%define pyelftoolsver 0.27
Source100: https://pypi.io/packages/source/d/docutils/docutils-%{docutilsver}.tar.gz
Source101: https://pypi.io/packages/source/P/Pygments/Pygments-%{pygmentsver}.tar.gz
Source102: https://pypi.io/packages/source/S/Sphinx/Sphinx-%{sphinxver}.tar.gz
Source103: https://pypi.io/packages/source/p/pyelftools/pyelftools-%{pyelftoolsver}.tar.gz

Patch0:    openvswitch-%{ovsver}.patch

# The DPDK is designed to optimize througput of network traffic using, among
# other techniques, carefully crafted assembly instructions.  As such it
# needs extensive work to port it to other architectures.
ExclusiveArch: x86_64 aarch64 ppc64le s390x

# Do not enable this otherwise YUM will break on any upgrade.
# Provides: openvswitch
Conflicts: openvswitch < 3.5
Conflicts: openvswitch-dpdk < 3.5
Conflicts: openvswitch2.10
Conflicts: openvswitch2.11
Conflicts: openvswitch2.12
Conflicts: openvswitch2.13
Conflicts: openvswitch2.14
Conflicts: openvswitch2.15
Conflicts: openvswitch2.16
Conflicts: openvswitch2.17
Conflicts: openvswitch3.0
Conflicts: openvswitch3.1
Conflicts: openvswitch3.2
Conflicts: openvswitch3.3
Conflicts: openvswitch3.4

# FIXME Sphinx is used to generate some manpages, unfortunately, on RHEL, it's
# in the -optional repository and so we can't require it directly since RHV
# doesn't have the -optional repository enabled and so TPS fails
%if %{external_sphinx}
BuildRequires: python3-sphinx
%else
# Sphinx dependencies
BuildRequires: python-devel
BuildRequires: python-setuptools
#BuildRequires: python2-docutils
BuildRequires: python-jinja2
BuildRequires: python-nose
#BuildRequires: python2-pygments
# docutils dependencies
BuildRequires: python-imaging
# pygments dependencies
BuildRequires: python-nose
%endif

BuildRequires: gcc gcc-c++ make
BuildRequires: autoconf automake libtool
BuildRequires: systemd-units systemd-rpm-macros openssl openssl-devel
BuildRequires: python3-devel python3-setuptools
BuildRequires: desktop-file-utils
BuildRequires: groff-base graphviz
BuildRequires: unbound-devel
BuildRequires: systemtap-sdt-devel
# make check dependencies
BuildRequires: procps-ng
%if %{with check_datapath_kernel}
BuildRequires: nmap-ncat
# would be useful but not available in RHEL or EPEL
#BuildRequires: pyftpdlib
%endif

%if %{with libcapng}
BuildRequires: libcap-ng libcap-ng-devel
%endif

%ifarch %{dpdkarches}
BuildRequires: meson
%if 0%{?rhel} > 8 || 0%{?fedora}
BuildRequires: python3-pyelftools
%endif
# DPDK driver dependencies
BuildRequires: zlib-devel numactl-devel libarchive-devel
# libarchive static dependencies
BuildRequires: bzip2-devel libacl-devel libxml2-devel libzstd-devel lz4-devel xz-devel
%ifarch x86_64
BuildRequires: rdma-core-devel >= 15 libmnl-devel
%endif

# Required by packaging policy for the bundled DPDK
Provides: bundled(dpdk) = %{dpdkver}
%endif

Requires: openssl iproute module-init-tools
#Upstream kernel commit 4f647e0a3c37b8d5086214128614a136064110c3
#Requires: kernel >= 3.15.0-0
Requires: openvswitch-selinux-extra-policy

%{?sysusers_requires_compat}
%if ! %rpm_supports_sysysers_m
Requires(post): /usr/sbin/usermod
%endif
Requires(post): /bin/sed
Requires(post): systemd-units
Requires(preun): systemd-units
Requires(postun): systemd-units
Obsoletes: openvswitch-controller <= 0:2.1.0-1

%if 0%{?rhel}
# sortedcontainers are not packaged on RHEL yet, but ovs includes it
%global __requires_exclude ^python%{python3_version}dist\\(sortedcontainers\\)$
%endif

%description
Open vSwitch provides standard network bridging functions and
support for the OpenFlow protocol for remote per-flow control of
traffic.

%package -n python3-%{pkgname}
Summary: Open vSwitch python3 bindings
License: ASL 2.0
Requires: %{pkgname} = %{?epoch:%{epoch}:}%{version}-%{release}
Provides: python-%{pkgname} = %{?epoch:%{epoch}:}%{version}-%{release}

%description -n python3-%{pkgname}
Python bindings for the Open vSwitch database

%package test
Summary: Open vSwitch testing utilities
License: ASL 2.0
BuildArch: noarch
Requires: python3-%{pkgname} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires: tcpdump

%description test
Utilities that are useful to diagnose performance and connectivity
issues in Open vSwitch setup.

%package devel
Summary: Open vSwitch OpenFlow development package (library, headers)
License: ASL 2.0
Requires: %{pkgname} = %{?epoch:%{epoch}:}%{version}-%{release}

%description devel
This provides shared library, libopenswitch.so and the openvswitch header
files needed to build an external application.

%if 0%{?rhel} == 8 || 0%{?fedora} > 28
%package -n network-scripts-%{name}
Summary: Open vSwitch legacy network service support
License: ASL 2.0
Requires: network-scripts
Supplements: (%{name} and network-scripts)

%description -n network-scripts-%{name}
This provides the ifup and ifdown scripts for use with the legacy network
service.
%endif

%if %{with ipsec}
%package ipsec
Summary: Open vSwitch IPsec tunneling support
License: ASL 2.0
Requires: python3-%{pkgname} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires: libreswan

%description ipsec
This package provides IPsec tunneling support for OVS tunnels.
%endif

%prep
%if 0%{?commit:1}
%setup -q -n ovs-%{commit} -a 10
%else
%setup -q -n ovs-%{ovsver} -a 10
%endif
%if ! %{external_sphinx}
%if 0%{?commit:1}
%setup -n ovs-%{commit} -q -D -T -a 100 -a 101 -a 102
%else
%setup -n ovs-%{ovsver} -q -D -T -a 100 -a 101 -a 102
%endif
%endif
%if 0%{?rhel} && 0%{?rhel} < 9
%if 0%{?commit:1}
%setup -n ovs-%{commit} -q -D -T -a 103
%else
%setup -n ovs-%{ovsver} -q -D -T -a 103
%endif
%endif

mv dpdk-*/ %{dpdkdir}/

%if 0%{?PATCH0:1}%{!?PATCH0:0}
%patch -P0 -p1
%endif

%build
%if 0%{?rhel} && 0%{?rhel} < 9
export PYTHONPATH="${PWD}/pyelftools-%{pyelftoolsver}"
%endif
# Build Sphinx on RHEL
%if ! %{external_sphinx}
export PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}%{_builddir}/pytmp/lib/python"
for x in docutils-%{docutilsver} Pygments-%{pygmentsver} Sphinx-%{sphinxver}; do
    pushd "$x"
    python2 setup.py install --home %{_builddir}/pytmp
    popd
done

export PATH="$PATH:%{_builddir}/pytmp/bin"
%endif

sed -i "s/^AC_INIT(openvswitch,.*,/AC_INIT(openvswitch, %{version},/" configure.ac

./boot.sh

%ifarch %{dpdkarches}
# Lets build DPDK first
cd %{dpdkdir}

ENABLED_DRIVERS=(
    bus/pci
    bus/vdev
    mempool/ring
    net/failsafe
    net/i40e
    net/ring
    net/vhost
    net/virtio
    net/tap
)

%ifarch x86_64
ENABLED_DRIVERS+=(
    bus/auxiliary
    bus/vmbus
    common/iavf
    common/mlx5
    net/bnxt
    net/enic
    net/iavf
    net/ice
    net/mlx5
    net/netvsc
    net/nfp
    net/qede
    net/vdev_netvsc
%if "%{dpdkver}" >= "23.11"
    baseband/acc
    common/nfp
%endif
)
%endif

%ifarch aarch64 x86_64
ENABLED_DRIVERS+=(
    net/e1000
    net/ixgbe
)
%endif

for driver in "${ENABLED_DRIVERS[@]}"; do
    enable_drivers="${enable_drivers:+$enable_drivers,}"$driver
done

# If doing any updates, this must be aligned with:
# https://access.redhat.com/articles/3538141
%if "%{dpdkver}" < "23.11"
DISABLED_LIBS=(
    gpudev
    kni
    jobstats
    power
)

for lib in "${DISABLED_LIBS[@]}"; do
    disable_libs="${disable_libs:+$disable_libs,}"$lib
done
%else
ENABLED_LIBS=(
    bbdev
    bitratestats
    bpf
    cmdline
    cryptodev
    dmadev
    gro
    gso
    hash
    ip_frag
    latencystats
    member
    meter
    metrics
    pcapng
    pdump
    security
    stack
    vhost
)

for lib in "${ENABLED_LIBS[@]}"; do
    enable_libs="${enable_libs:+$enable_libs,}"$lib
done
%endif

%set_build_flags
%__meson --prefix=%{_builddir}/dpdk-build \
         --buildtype=plain \
%if "%{dpdkver}" < "23.11"
         -Ddisable_libs="$disable_libs" \
%else
         -Denable_libs="$enable_libs" \
%endif
         -Ddisable_apps="*" \
         -Denable_drivers="$enable_drivers" \
         -Dplatform=generic \
         -Dmax_ethports=1024 \
         -Dmax_numa_nodes=8 \
         -Dtests=false \
         %{_vpath_builddir}
%meson_build
%__meson install -C %{_vpath_builddir} --no-rebuild

# FIXME currently with LTO enabled OVS tries to link with both static and shared libraries
rm -v %{_builddir}/dpdk-build/%{_lib}/*.so*

# Generate a list of supported drivers, its hard to tell otherwise.
cat << EOF > README.DPDK-PMDS
DPDK drivers included in this package:

EOF

for f in %{_builddir}/dpdk-build/%{_lib}/librte_net_*.a; do
    basename ${f} | cut -c12- | cut -d. -f1 | tr [:lower:] [:upper:]
done >> README.DPDK-PMDS

cat << EOF >> README.DPDK-PMDS

For further information about the drivers, see
http://dpdk.org/doc/guides-%{dpdksver}/nics/index.html
EOF

cd -
%endif

# And now for OVS...
mkdir build-shared build-static
pushd build-shared
ln -s ../configure
%configure \
%if %{with libcapng}
        --enable-libcapng \
%else
        --disable-libcapng \
%endif
        --disable-static \
        --enable-shared \
        --enable-ssl \
        --with-pkidir=%{_sharedstatedir}/openvswitch/pki \
        --enable-usdt-probes \
        --disable-afxdp \
        --with-version-suffix=-%{release}
make %{?_smp_mflags}
popd
pushd build-static
ln -s ../configure
%ifarch %{dpdkarches}
PKG_CONFIG_PATH=%{_builddir}/dpdk-build/%{_lib}/pkgconfig \
%endif
%configure \
%if %{with libcapng}
        --enable-libcapng \
%else
        --disable-libcapng \
%endif
        --enable-ssl \
%ifarch %{dpdkarches}
        --with-dpdk=static \
%endif
        --with-pkidir=%{_sharedstatedir}/openvswitch/pki \
        --enable-usdt-probes \
        --disable-afxdp \
        --with-version-suffix=-%{release}
make %{?_smp_mflags}
popd

/usr/bin/python3 build-aux/dpdkstrip.py \
        --dpdk \
        < rhel/usr_lib_systemd_system_ovs-vswitchd.service.in \
        > rhel/usr_lib_systemd_system_ovs-vswitchd.service

%install
rm -rf $RPM_BUILD_ROOT
make -C build-shared install sbin_PROGRAMS=ovsdb/ovsdb-server DESTDIR=$RPM_BUILD_ROOT
make -C build-static install bin_PROGRAMS= sbin_PROGRAMS=vswitchd/ovs-vswitchd DESTDIR=$RPM_BUILD_ROOT

install -d -m 0755 $RPM_BUILD_ROOT%{_rundir}/openvswitch
install -d -m 0750 $RPM_BUILD_ROOT%{_localstatedir}/log/openvswitch
install -d -m 0755 $RPM_BUILD_ROOT%{_sysconfdir}/openvswitch

install -p -D -m 0644 %{SOURCE2} $RPM_BUILD_ROOT%{_sysusersdir}/openvswitch.conf
%ifarch %{dpdkarches}
install -p -D -m 0644 %{SOURCE3} $RPM_BUILD_ROOT%{_sysusersdir}/openvswitch-hugetlbfs.conf
%endif

install -p -D -m 0644 rhel/usr_lib_udev_rules.d_91-vfio.rules \
        $RPM_BUILD_ROOT%{_udevrulesdir}/91-vfio.rules

install -p -D -m 0644 \
        rhel/usr_share_openvswitch_scripts_systemd_sysconfig.template \
        $RPM_BUILD_ROOT/%{_sysconfdir}/sysconfig/openvswitch

for service in openvswitch ovsdb-server ovs-vswitchd \
               ovs-delete-transient-ports; do
        install -p -D -m 0644 \
                        rhel/usr_lib_systemd_system_${service}.service \
                        $RPM_BUILD_ROOT%{_unitdir}/${service}.service
done

%if %{with ipsec}
install -p -D -m 0644 rhel/usr_lib_systemd_system_openvswitch-ipsec.service \
                      $RPM_BUILD_ROOT%{_unitdir}/openvswitch-ipsec.service
%endif

install -m 0755 rhel/etc_init.d_openvswitch \
        $RPM_BUILD_ROOT%{_datadir}/openvswitch/scripts/openvswitch.init

install -p -D -m 0644 rhel/etc_openvswitch_default.conf \
        $RPM_BUILD_ROOT/%{_sysconfdir}/openvswitch/default.conf

install -p -D -m 0644 rhel/etc_logrotate.d_openvswitch \
        $RPM_BUILD_ROOT/%{_sysconfdir}/logrotate.d/openvswitch

install -m 0644 vswitchd/vswitch.ovsschema \
        $RPM_BUILD_ROOT/%{_datadir}/openvswitch/vswitch.ovsschema

%if 0%{?rhel} < 9
install -d -m 0755 $RPM_BUILD_ROOT/%{_sysconfdir}/sysconfig/network-scripts/
install -p -m 0755 rhel/etc_sysconfig_network-scripts_ifdown-ovs \
        $RPM_BUILD_ROOT/%{_sysconfdir}/sysconfig/network-scripts/ifdown-ovs
install -p -m 0755 rhel/etc_sysconfig_network-scripts_ifup-ovs \
        $RPM_BUILD_ROOT/%{_sysconfdir}/sysconfig/network-scripts/ifup-ovs
%endif

install -d -m 0755 $RPM_BUILD_ROOT%{python3_sitelib}
cp -a $RPM_BUILD_ROOT/%{_datadir}/openvswitch/python/ovstest \
        $RPM_BUILD_ROOT%{python3_sitelib}

# Build the JSON C extension for the Python lib (#1417738)
pushd python
(
export CPPFLAGS="-I ../include -I ../build-shared/include"
export LDFLAGS="%{__global_ldflags} -L $RPM_BUILD_ROOT%{_libdir}"
%py3_build
%py3_install
[ -f "$RPM_BUILD_ROOT/%{python3_sitearch}/ovs/_json$(python3-config --extension-suffix)" ]
)
popd

rm -rf $RPM_BUILD_ROOT/%{_datadir}/openvswitch/python/

install -d -m 0755 $RPM_BUILD_ROOT/%{_sharedstatedir}/openvswitch

install -d -m 0755 $RPM_BUILD_ROOT%{_prefix}/lib/firewalld/services/

install -p -D -m 0755 \
        rhel/usr_share_openvswitch_scripts_ovs-systemd-reload \
        $RPM_BUILD_ROOT%{_datadir}/openvswitch/scripts/ovs-systemd-reload

touch $RPM_BUILD_ROOT%{_sysconfdir}/openvswitch/conf.db
# The db needs special permission as IPsec Pre-shared keys are stored in it.
chmod 0640 $RPM_BUILD_ROOT%{_sysconfdir}/openvswitch/conf.db

touch $RPM_BUILD_ROOT%{_sysconfdir}/openvswitch/system-id.conf

# remove unpackaged files
rm -f $RPM_BUILD_ROOT/%{_bindir}/ovs-benchmark \
        $RPM_BUILD_ROOT/%{_bindir}/ovs-docker \
        $RPM_BUILD_ROOT/%{_bindir}/ovs-parse-backtrace \
        $RPM_BUILD_ROOT/%{_bindir}/ovs-testcontroller \
        $RPM_BUILD_ROOT/%{_sbindir}/ovs-vlan-bug-workaround \
        $RPM_BUILD_ROOT/%{_mandir}/man1/ovs-benchmark.1* \
        $RPM_BUILD_ROOT/%{_mandir}/man8/ovs-testcontroller.* \
        $RPM_BUILD_ROOT/%{_mandir}/man8/ovs-vlan-bug-workaround.8*

%if ! %{with ipsec}
rm -f $RPM_BUILD_ROOT/%{_datadir}/openvswitch/scripts/ovs-monitor-ipsec
%endif

# remove ovn unpackages files
rm -f $RPM_BUILD_ROOT%{_bindir}/ovn*
rm -f $RPM_BUILD_ROOT%{_mandir}/man1/ovn*
rm -f $RPM_BUILD_ROOT%{_mandir}/man5/ovn*
rm -f $RPM_BUILD_ROOT%{_mandir}/man7/ovn*
rm -f $RPM_BUILD_ROOT%{_mandir}/man8/ovn*
rm -f $RPM_BUILD_ROOT%{_datadir}/openvswitch/ovn*
rm -f $RPM_BUILD_ROOT%{_datadir}/openvswitch/scripts/ovn*
rm -f $RPM_BUILD_ROOT%{_includedir}/ovn/*

%check
%if %{with check}
    pushd build-static
    touch resolv.conf
    export OVS_RESOLV_CONF=$(pwd)/resolv.conf
    if make check TESTSUITEFLAGS='%{_smp_mflags}' ||
       make check TESTSUITEFLAGS='--recheck'; then :;
    else
        cat tests/testsuite.log
        exit 1
    fi
    popd
%endif
%if %{with check_datapath_kernel}
    pushd build-static
    if make check-kernel RECHECK=yes; then :;
    else
        cat tests/system-kmod-testsuite.log
        exit 1
    fi
    popd
%endif

%preun
%if 0%{?systemd_preun:1}
    %systemd_preun openvswitch.service
%else
    if [ $1 -eq 0 ] ; then
    # Package removal, not upgrade
        /bin/systemctl --no-reload disable openvswitch.service >/dev/null 2>&1 || :
        /bin/systemctl stop openvswitch.service >/dev/null 2>&1 || :
    fi
%endif

%pre
%sysusers_create_compat %{SOURCE2}
%ifarch %{dpdkarches}
%sysusers_create_compat %{SOURCE3}
%if ! %rpm_supports_sysysers_m
usermod -a -G hugetlbfs openvswitch
%endif
%endif

%post
if [ $1 -eq 1 ]; then
    sed -i 's:^#OVS_USER_ID=:OVS_USER_ID=:' /etc/sysconfig/openvswitch

%ifarch %{dpdkarches}
    sed -i \
        's@OVS_USER_ID="openvswitch:openvswitch"@OVS_USER_ID="openvswitch:hugetlbfs"@'\
        /etc/sysconfig/openvswitch
%endif
fi
chown -R openvswitch:openvswitch /etc/openvswitch

%if 0%{?systemd_post:1}
    %systemd_post openvswitch.service
%else
    # Package install, not upgrade
    if [ $1 -eq 1 ]; then
        /bin/systemctl daemon-reload >dev/null || :
    fi
%endif

%postun
%if 0%{?systemd_postun:1}
    %systemd_postun openvswitch.service
%else
    /bin/systemctl daemon-reload >/dev/null 2>&1 || :
%endif

%triggerun -- openvswitch < 2.5.0-22.git20160727%{?dist}
# old rpm versions restart the service in postun, but
# due to systemd some preparation is needed.
if systemctl is-active openvswitch >/dev/null 2>&1 ; then
    /usr/share/openvswitch/scripts/ovs-ctl stop >/dev/null 2>&1 || :
    systemctl daemon-reload >/dev/null 2>&1 || :
    systemctl stop openvswitch ovsdb-server ovs-vswitchd >/dev/null 2>&1 || :
    systemctl start openvswitch >/dev/null 2>&1 || :
fi
exit 0

%files -n python3-%{pkgname}
%{python3_sitearch}/ovs
%{python3_sitearch}/ovs-*.egg-info
%if "%{version}" >= "3.5.0"
%{_bindir}/ovs-flowviz
%{_mandir}/man8/ovs-flowviz.8*
%endif
%doc LICENSE

%files test
%{_bindir}/ovs-pcap
%{_bindir}/ovs-tcpdump
%{_bindir}/ovs-tcpundump
%{_datadir}/openvswitch/scripts/usdt/*
%{_mandir}/man1/ovs-pcap.1*
%{_mandir}/man8/ovs-tcpdump.8*
%{_mandir}/man1/ovs-tcpundump.1*
%{_bindir}/ovs-test
%{_bindir}/ovs-vlan-test
%{_bindir}/ovs-l3ping
%{_mandir}/man8/ovs-test.8*
%{_mandir}/man8/ovs-vlan-test.8*
%{_mandir}/man8/ovs-l3ping.8*
%{python3_sitelib}/ovstest

%files devel
%{_libdir}/*.so
%{_libdir}/pkgconfig/*.pc
%{_includedir}/openvswitch/*
%{_includedir}/openflow/*
%exclude %{_libdir}/*.a
%exclude %{_libdir}/*.la

%if 0%{?rhel} == 8 || 0%{?fedora} > 28
%files -n network-scripts-%{name}
%{_sysconfdir}/sysconfig/network-scripts/ifup-ovs
%{_sysconfdir}/sysconfig/network-scripts/ifdown-ovs
%endif

%files
%defattr(-,openvswitch,openvswitch)
%dir %{_sysconfdir}/openvswitch
%{_sysconfdir}/openvswitch/default.conf
%config %ghost %verify(not owner group md5 size mtime) %{_sysconfdir}/openvswitch/conf.db
%ghost %attr(0600,-,-) %verify(not owner group md5 size mtime) %{_sysconfdir}/openvswitch/.conf.db.~lock~
%config %ghost %{_sysconfdir}/openvswitch/system-id.conf
%defattr(-,root,root)
%config(noreplace) %verify(not md5 size mtime) %{_sysconfdir}/sysconfig/openvswitch
%{_sysconfdir}/bash_completion.d/ovs-appctl-bashcomp.bash
%{_sysconfdir}/bash_completion.d/ovs-vsctl-bashcomp.bash
%config(noreplace) %{_sysconfdir}/logrotate.d/openvswitch
%{_unitdir}/openvswitch.service
%{_unitdir}/ovsdb-server.service
%{_unitdir}/ovs-vswitchd.service
%{_unitdir}/ovs-delete-transient-ports.service
%{_datadir}/openvswitch/scripts/openvswitch.init
%{_datadir}/openvswitch/scripts/ovs-check-dead-ifs
%{_datadir}/openvswitch/scripts/ovs-lib
%{_datadir}/openvswitch/scripts/ovs-save
%{_datadir}/openvswitch/scripts/ovs-vtep
%{_datadir}/openvswitch/scripts/ovs-ctl
%{_datadir}/openvswitch/scripts/ovs-kmod-ctl
%{_datadir}/openvswitch/scripts/ovs-systemd-reload
%config %{_datadir}/openvswitch/local-config.ovsschema
%config %{_datadir}/openvswitch/vswitch.ovsschema
%config %{_datadir}/openvswitch/vtep.ovsschema
%{_bindir}/ovs-appctl
%{_bindir}/ovs-dpctl
%{_bindir}/ovs-ofctl
%{_bindir}/ovs-vsctl
%{_bindir}/ovsdb-client
%{_bindir}/ovsdb-tool
%{_bindir}/ovs-pki
%{_bindir}/vtep-ctl
%{_libdir}/*.so.*
%{_sbindir}/ovs-vswitchd
%{_sbindir}/ovsdb-server
%{_mandir}/man1/ovsdb-client.1*
%{_mandir}/man1/ovsdb-server.1*
%{_mandir}/man1/ovsdb-tool.1*
%{_mandir}/man5/ovsdb.5*
%{_mandir}/man5/ovsdb.local-config.5*
%{_mandir}/man5/ovsdb-server.5.*
%{_mandir}/man5/ovs-vswitchd.conf.db.5*
%{_mandir}/man5/vtep.5*
%{_mandir}/man7/ovsdb-server.7*
%{_mandir}/man7/ovsdb.7*
%{_mandir}/man7/ovs-actions.7*
%{_mandir}/man7/ovs-fields.7*
%{_mandir}/man8/vtep-ctl.8*
%{_mandir}/man8/ovs-appctl.8*
%{_mandir}/man8/ovs-ctl.8*
%{_mandir}/man8/ovs-dpctl.8*
%{_mandir}/man8/ovs-kmod-ctl.8.*
%{_mandir}/man8/ovs-ofctl.8*
%{_mandir}/man8/ovs-pki.8*
%{_mandir}/man8/ovs-vsctl.8*
%{_mandir}/man8/ovs-vswitchd.8*
%{_mandir}/man8/ovs-parse-backtrace.8*
%{_udevrulesdir}/91-vfio.rules
%doc LICENSE NOTICE README.rst NEWS rhel/README.RHEL.rst
%ifarch %{dpdkarches}
%doc %{dpdkdir}/README.DPDK-PMDS
%attr(750,openvswitch,hugetlbfs) %verify(not owner group) /var/log/openvswitch
%else
%attr(750,openvswitch,openvswitch) %verify(not owner group) /var/log/openvswitch
%endif
/var/lib/openvswitch
%ghost %attr(755,root,root) %verify(not owner group) %{_rundir}/openvswitch
%{_datadir}/openvswitch/bugtool-plugins/
%{_datadir}/openvswitch/scripts/ovs-bugtool-*
%{_bindir}/ovs-dpctl-top
%{_sbindir}/ovs-bugtool
%{_mandir}/man8/ovs-dpctl-top.8*
%{_mandir}/man8/ovs-bugtool.8*
%if (0%{?rhel} && 0%{?rhel} <= 7) || (0%{?fedora} && 0%{?fedora} < 29)
%{_sysconfdir}/sysconfig/network-scripts/ifup-ovs
%{_sysconfdir}/sysconfig/network-scripts/ifdown-ovs
%endif
%{_sysusersdir}/openvswitch.conf
%ifarch %{dpdkarches}
%{_sysusersdir}/openvswitch-hugetlbfs.conf
%endif

%if %{with ipsec}
%files ipsec
%{_datadir}/openvswitch/scripts/ovs-monitor-ipsec
%{_unitdir}/openvswitch-ipsec.service
%endif

%changelog
* Thu Jul 24 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.1-43
- Merging redhat subtree [RH git: 99d36d275f]
    Commit list:
    7371395900 Be sure to have 0 as minimum patch version


* Tue Jul 22 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.1-42
- Merging upstream branch-3.5 [RH git: ffc68a7c83]
    Commit list:
    a62afea479 ofproto: Move group-modify to mod_start instead of mod_finish.


* Tue Jul 15 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.1-41
- Merging upstream branch-3.5 [RH git: 6c3ee0830a]
    Commit list:
    80456ba706 dpif: Fix infinite netlink loop in dpif_execute_helper_cb. ()


* Thu Jul 10 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.1-40
- Merging redhat subtree [RH git: 031bce038c]
    Commit list:
    fd2f7e50b6 Fix to return the released version


* Tue Jul 08 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.1-39
- Merging upstream branch-3.5 [RH git: b5e9f8aeeb]
    Commit list:
    a342be5e21 mcast-snooping: Properly check MLD packet length.


* Fri Jul 04 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.1-38
- Merging upstream branch-3.5 [RH git: 004336cc42]
    Commit list:
    0f69bf09e2 seq: Fix deadlock with the time_init. (FDP-1493)


* Tue Jul 01 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.1-37
- Merging upstream branch-3.5 [RH git: ecf95b8b04]
    Commit list:
    9d63aa13cf netdev-dpdk: Remove unused macro for TSO offloads.


* Wed Jun 25 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.1-36
- Merging upstream branch-3.5 [RH git: c2b6c48ada]
    Commit list:
    5fdde7c491 tests: ipsec: Adjust status checks for upcoming Libreswan 5.3.
    ee4bfd352b ipsec: libreswan: Remove old certs before importing new ones. (FDP-1473)


* Mon Jun 23 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.1-35
- Merging upstream branch-3.5 [RH git: 82e5d8b20f]
    Commit list:
    0e88df3e08 cirrus: Update to FreeBSD 14.3 and 13.5.


* Fri Jun 20 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.1-34
- Merging upstream branch-3.5 [RH git: 2d95fa3c95]
    Commit list:
    eb45bd3dcc python: idl: Don't notify the application on _Server database updates.


* Mon Jun 16 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.1-33
- Merging upstream branch-3.5 [RH git: f3dc511b5e]
    Commit list:
    0be3a62d0a lldp: Fix out of bound write in chassisid_to_string.
    ec25716cbf conntrack: Allow inner NAT of related fragments. (FDP-136)


* Fri Jun 06 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.1-32
- Merging dpdk subtree [RH git: 82f8619665]
    Commit list:
    c8f4fc655a Merge tag 'v24.11.2' into 24.11
    4c5634de9f version: 24.11.2
    0955b77fb9 net/ixgbe: fix VF registers for E610
    03f2ed63a5 version: 24.11.2-rc1
    2d28802d04 dma/idxd: add device ids for new HW versions
    29ff6a9399 net/mlx5/hws: fix DV FT type convert
    20a6a691b2 net/ixgbe: add checks for E610 VF
    c77400b426 eal: fix undetected NUMA nodes
    f06641c1ad doc: add no-IOMMU mode in devbind tool guide
    ecedc28faf examples/ipsec-secgw: fix cryptodev and eventdev IDs
    b540e51a86 examples/flow_filtering: fix IPv4 matching snippet
    aa00669001 pdump: clear statistics when enabled
    cae454d4fc dts: fix smoke tests docstring
    e189913951 common/qat: fix devargs parsing
    29a23f6fa8 baseband/acc: fix queue setup failure clean up
    699d7237b6 net/mlx5: fix GENEVE parser cleanup
    b3c8347553 common/mlx5: add device duplication function
    9d941764d9 net/mlx5: fix GRE matching on root table
    9ca66f3f0c net/mlx5: fix NAT64 register selection
    80d22471ae net/mlx5: fix mark action validation in FDB mode
    116949c7a7 net/mlx5: fix IPIP tunnel verification
    44d0ab5afc net/mlx5: fix flow matching GENEVE options
    a9b2ac1bf3 net/mlx5: fix flow group ID for action translation
    535cab510a net/mlx5: fix non-template flow validation on create
    3057c26c7f net/mlx5: fix non-template flow validation
    f998084dbb net/mlx5/hws: fix GTP flags matching
    88c582b391 net/mlx5: fix error info in actions construct
    a1aa7eba64 net/mlx5: fix non-template set VLAN VID
    9a3c182073 net/mlx5/hws: fix crash using represented port without ID
    a41da12914 net/mlx5: fix LACP packet handling in isolated mode
    3d96eb2c96 net/mlx5: fix hairpin queue release
    eac74e15d9 net/iavf: fix crash on app exit on FreeBSD
    f19ad7db5c net/iavf: check interrupt registration failure
    1ea4b841a3 net/ice: fix dropped packets when using VRRP
    12e9bbdcb1 net/ice: fix flow engines order
    427272a2a9 net/iavf: fix mbuf release in Arm multi-process
    4bbe513ff7 net/bnxt: fix epoch bit calculation
    d28cb22b31 doc: fix year of final LTS release
    1deef2b44d ci: fix ccache for Ubuntu 22.04
    144a7f91b8 ci: point at GitHub mirror
    bf6f4ce1cd doc: update ionic driver guide
    d7159d076a test/dma: fix pointers in IOVA as PA mode
    035db014b8 crypto/qat: fix SM3 state size
    e87cadfd7e test/crypto: fix check for OOP header data
    1e5703cce5 crypto/openssl: validate incorrect RSA signature
    46452e9f6b test/crypto: remove unused variable
    1b3d7199b2 crypto/cnxk: fix asymmetric operation status code
    c0be494e48 examples/ipsec-secgw: fix IV length in CTR 192/256
    171bc627e1 test/crypto: fix AES-ECB test lengths
    cd6fd838ee stack: fix pop in C11 implementation
    4645bd6fb0 common/cnxk: fix inbound IPsec SA setup
    5053ca6ef6 net/mlx5: fix hardware packet type translation
    f43c794f60 net/mlx5: fix actions translation error overwrite
    88819b70bb net/mlx5: fix crash with null flow list creation
    daeec245a6 net/mlx5: fix leak in HWS flow counter action
    6a821d8a77 net/mlx5/hws: fix fragmented packet type matching
    1abcbab130 net/ixgbe: fix minimum Rx/Tx descriptors
    92c5c5fc42 net/ixgbe: fix crashes in secondary processes
    7fbe0b6f02 net/e1000: fix crashes in secondary processes
    1bc35ac7c9 test/event: fix number of queues in eventdev conf
    b5906479c8 event/dlb2: fix event weight handling in SSE code path
    4ebec010a0 test/bbdev: update FFT test vectors
    3cd431c14c vhost: check descriptor chains length
    be57372461 examples/vhost_crypto: fix user callbacks
    35d722b7a1 vhost/crypto: skip fetch before vring init
    fb93f6ea0b net/nfp: fix init failure handling
    4ee60b5f8f bus/pci: fix registered device name
    0b3b586e75 net/nfp: fix representor port statistics
    cbc1bf3f72 net/txgbe: remove useless condition for SW-FW sync
    9d33d68367 net/ngbe: fix WOL and NCSI capabilities
    220244287b app/testpmd: fix out-of-bound reference in offload config
    bb87bcb247 net/mana: fix multi-process tracking
    399b59e5b4 app/testpmd: avoid crash in DCB config
    fdecbdb391 app/testpmd: show all DCB priority TC map
    17fe408765 ethdev: fix registers info request
    fa4dd4e722 app/testpmd: use VXLAN flow flags from user if set
    55cebd0489 doc: add VXLAN matching requirement in mlx5 guide
    ff3e9c0712 doc: fix feature flags for queue start/stop
    0b181fd78d net/netvsc: remove device if its net devices removed
    166d4b2a49 net/netvsc: scan all net devices under the PCI device
    e22b7840f4 ci: build with MSVC in GHA
    39594cdfcb doc: add two more tested Intel NICs in 24.11
    30cc77f4b2 doc: add tested platforms with NVIDIA NICs in 24.11
    5382502b31 mempool: fix errno in empty create
    627dd0d91a eal/linux: remove useless assignments
    b0ebe586b2 common/cnxk: fix null check
    240570228e examples/l3fwd: fix socket ID check
    5c535b99b8 net/qede: fix nested loops
    9faf97c9d6 net/dpaa2: fix bitmask truncation
    2e4228c1ad net/dpaa: fix bitmask truncation
    dc4d8ee070 event/dpaa: fix bitmask truncation
    ef9b860cec crypto/dpaa_sec: fix bitmask truncation
    15e631a10c crypto/dpaa2_sec: fix bitmask truncation
    a38040c143 net/hinic: fix flow type bitmask overflow
    3eed0aca90 examples/ptpclient: fix message parsing
    ce8ae4502c net/qede: fix debug messages array
    5550f484d4 eal: fix devargs layers parsing out of bounds
    630bb8e5d0 raw/cnxk_gpio: fix file descriptor leak
    272df7dc62 net/cpfl: fix representor parsing log
    cd5ba7e5d6 net/hns3: fix reset timeout
    e38a5f52e8 net/hns3: fix copper port initialization
    6375e577f8 net/intel: fix build with icx
    a805904f88 net/intel: fix void functions returning a value
    875cdf78a6 common/idpf: fix void function returning a value
    a4739a0dd4 net/e1000/base: skip management check for 82575
    54d89cacab net/e1000/base: fix unchecked return
    f0c0d2ff0e net/e1000/base: fix reset for 82580
    3f1f64c713 net/e1000/base: fix NVM data type in bit shift
    967197d573 net/e1000/base: fix bitwise operation type
    85ec3dfc67 net/e1000/base: fix uninitialized variable
    03970ad009 net/e1000/base: fix data type in MAC hash
    599c0373d9 net/e1000/base: fix MAC address hash bit shift
    b7d74fdd63 net/e1000/base: fix iterator type
    dddb2f7b48 net/e1000/base: correct mPHY access logic
    dd2a3409a5 net/e1000/base: fix semaphore timeout value
    accc504139 net/igc/base: fix NVM data type in bit shift
    3bb018be50 net/igc/base: fix data type in MAC hash
    4e2a4f3e7c net/igc/base: fix MAC address hash bit shift
    a2c638ce0b net/igc/base: fix iterator type
    53b1a0379f net/igc/base: fix semaphore timeout value
    1e1ea5adb2 net/igc/base: fix unused value
    d488f162e7 net/igc/base: fix typo in LTR calculation
    00c6f1273d net/igc/base: fix LTR for i225
    916dc6644e net/igc/base: reset loop variable
    0f0b0bd390 net/igc/base: increase PHY power up delay
    9455640366 net/igc/base: fix bitwise operation type
    65e9bf364b net/igc/base: fix infinite loop
    76752353f7 net/igc/base: fix deadlock when writing i225 register
    c38557155b net/mlx5: fix GRE flow match with SWS
    c6eafb6fe0 net/mlx5: fix flush of non-template flow rules
    f00e13b2b5 net/mlx5: fix crash in non-template metadata split
    5879ea0136 net/mlx5: adjust actions per rule limitation
    0ac63e172b net/mlx5: fix Netlink socket leak
    0459266ffc net/bnxt: address uninitialized variables
    72308e8f78 net/bnxt: fix overflow
    aa3df07ee1 net/bnxt: fix overflow
    434be46b35 net/bnxt: fix dead code
    6eaaefeece net/bnxt: fix crash when representor is re-attached
    165e2879f3 net/bnxt: fix Rx handler
    ae99f14c94 net/bnxt: fix indication of allocation
    17c59ba22a eal/x86: defer power intrinsics variable allocation
    5803893830 power: defer lcore variable allocation
    e07b9b8acd random: defer seeding to EAL init
    f6dc4ee6b4 build: force GCC 15 to initialize padding bits
    17320be508 vhost: fix FD entries cleanup
    1298fbb1c0 vhost: add null callback checks
    69fe60c6d7 ethdev: fix functions available in new device event
    a40425158c net/mana: do not ring short doorbell for every mbuf alloc
    685ac1bd0c net/af_packet: fix socket close on device stop
    1e055d1d2c use Python raw string notation
    4ffa336f68 dts: fix pass rate edge case in results
    79dd2b794e dts: fix MTU set command
    73bc6c422e buildtools: fix some Python regex syntax warnings
    9378b4e94d ptr_compress: fix build with Arm SVE
    9191c6d2c7 service: fix getting service lcore attributes
    72cae7066a eal/linux: fix memseg length in legacy mem init
    2ac9abd53d log: fix systemd journal socket open
    1ea001c6d3 gro: fix unprocessed IPv4 packets
    d830d6989f net/cnxk: fix NIX send header L3 type
    0ee5bed6e5 net/ice: fix flows handling
    878de746e3 net/nfp: fix firmware load from flash
    c8a72ba74a net/nfp: fix multi-PF control flag
    64c3aa631f net/nfp: fix misuse of function return values
    7f3506343c net/nfp: fix multiple PFs check from NSP
    9873a135bf net/gve: allocate Rx QPL pages using malloc
    527874f615 net/enetfec: remove useless assignment
    f980e6fb22 net/octeon_ep: remove useless assignment
    ec9f33f1da crypto/virtio: fix data queues iteration
    5d53e26001 cryptodev: fix C++ include
    2ecc6d401b crypto/openssl: fix CMAC auth context update
    df76613de6 crypto/virtio: fix redundant queue free
    fcd0f442fa eventdev: fix format string data type in log messages
    d94d788b49 common/cnxk: fix DPI mailbox structure
    8ed2702aff common/cnxk: fix atomic load in batch ops
    0409230b3f net/ice: fix memory leak in scalar Rx
    15e0157ef8 net/iavf: remove reset of Tx prepare function pointer
    00ef3d8f8f net/ixgbe/base: add missing buffer copy for ACI
    7bdfd8d853 net/ixgbe/base: fix driver hang in VM
    f3fddb3b10 net/ixgbe/base: remove 2.5/5G from auto-negotiation for E610
    194e3b363d net/ixgbe/base: fix TSAM checking return value
    ecae1f6c9d net/ixgbe: fix E610 support in flow engine
    a3ee0fe355 net/mlx5: fix unneeded stub flow table allocation
    fbc041172e net/mlx5: fix leak of flow action data list
    a0008d4df0 net/mlx5: fix polling CQEs
    08bb999893 net/sfc: remove unnecessary assignment
    1d3a36ce47 examples/flow_filtering: remove duplicate assignment
    5ad1682931 net/hns3: rename RAS module
    4d38497807 net/hns3: remove PVID info dump for VF
    ebdb2edada net/hns3: fix mbuf freeing in simple Tx path
    f47b48eff7 net/bonding: fix dedicated queue setup
    8ed4c26a45 test/bonding: fix active backup receive test
    054215a033 net/nfp: fix VF link speed
    08a31a7f92 net/ena: fix missing default LLQ policy
    21948b12f3 eal/x86: fix some intrinsics header include for Windows
    6f318c9adf examples/flow_filtering: fix build with GCC 15
    ee7a18ee16 net/thunderx/base: fix build with GCC 15
    6e0d453c34 crypto/cnxk: fix build with GCC 15
    5198bb1395 vhost: reset packets count when not ready
    821f370cbf vhost: fix log when setting max queue num
    a9d22c1962 vhost: check GSO size validity
    f57032f437 vhost: clear ring addresses when getting vring base
    bed7252622 test/ring: fix init with custom number of lcores
    53bc170b2a log: fix double free on cleanup


* Tue Jun 03 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.1-31
- Merging upstream branch-3.5 [RH git: 717379414d]
    Commit list:
    a0f636163b sparse: Define new AVX10 includes added in GCC >= 15.


* Mon Jun 02 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.1-30
- Merging upstream branch-3.5 [RH git: 91de5e9c80]
    Commit list:
    deb1d61d1a Prepare for 3.5.2.
    647d1611b5 Set release date for 3.5.1.


* Mon Jun 02 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-29
- Merging upstream branch-3.5 [RH git: ef8a65d607]
    Commit list:
    0094a6abae sparse: Add workaround for OpenSSL configuration.


* Fri May 30 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-28
- Merging upstream branch-3.5 [RH git: d278fb9060]
    Commit list:
    b4b42fc852 flow: Fix checksum offloads with simple match.


* Fri May 30 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-27
- Merging upstream branch-3.5 [RH git: 3952c9bb74]
    Commit list:
    658a4ad20b dpdk: Use DPDK 24.11.2 release for OVS 3.5.
    b2a276b738 netdev-dpdk: Fix possible memory leak in vhost stats.


* Mon May 26 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-26
- Merging upstream branch-3.5 [RH git: 2f5b85bba3]
    Commit list:
    5cfcef1a26 tests: classifier: Add a stress test for prefixes reconfiguration.
    f2ae1aedab classifier: Fix race for prefix tree configuration. ()
    892d5256d3 tests: classifier: Fix the rule number check during trie verification.


* Thu May 22 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-25
- Merging upstream branch-3.5 [RH git: 0946805f41]
    Commit list:
    3e8324dbbe netdev-linux: Fix offloads for IPv6 UDP packets.
    16bf59565b netdev-native-tnl: Do not validate already checked checksum.
    00b477d170 conntrack: Fix embedded checksums in ICMP errors.
    b5bcafd76e conntrack: Do not validate already checked checksum.
    65f14c016a ipf: Consider checksum only for fragmented packets.
    78ad02c3c5 dpif-netdev: Enhance checksum coverage.
    a0bf478e0a flow: Fix bad IP checksum flag.


* Wed May 21 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-24
- Merging redhat subtree [RH git: df306fdb52]
    Commit list:
    e8ee521316 Update README.rst with an example of push command and a warning


* Fri May 16 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-23
- Merging upstream branch-3.5 [RH git: b87a6256f1]
    Commit list:
    5e0d462d32 ipsec: libreswan: Fix premature reconciliation of just added tunnels. (FDP-1364)


* Tue May 13 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-22
- Merging upstream branch-3.5 [RH git: 171106cacf]
    Commit list:
    544812b540 github: Add a permanent workaround for malformed /etc/hosts.
    4b88bbb9ff tests: Run IPv6 ct fragmentation tests in different zones. (FDP-1339)


* Sat May 10 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-21
- Merging redhat subtree [RH git: 385ea6cc64]
    Commit list:
    864c127d25 README.rst: Add "Starting an embargoed CVE branch" section


* Wed Apr 30 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-20
- Merging upstream branch-3.5 [RH git: 22305012f8]
    Commit list:
    1b54242546 python: idl: Clear rows without losing indexes.


* Mon Apr 28 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-19
- Merging upstream branch-3.5 [RH git: 5ee718d9bb]
    Commit list:
    06fc29722b ipsec: libreswan: Fix detection of loaded IPv6 connections. (FDP-1328)


* Fri Apr 25 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-18
- Merging upstream branch-3.5 [RH git: d59e5586ba]
    Commit list:
    9db2bd471a python: Add example usage section to README.
    34775413d1 python: Populate README with minimal context.
    7849873571 python: Add 'long_description' to 'setup.py'.
    31f2f28ebc python: Don't leave file handles open.
    6ed8cef12b uuid: Fix a warning about zero byte truncation in the template.
    fa7963fc42 dpdk: Fix main lcore on systems with many cores. (FDP-1312)
    55bb34699b ovs-vtep: Fix vlan binding.
    9e7d897cab ipf: Maintain packet zone and direction. (FDP-1052)
    80273f0198 ipf: Don't send expired frags. (FDP-1052)
    47dd013ae3 netdev-dpdk: Fix device info return value check.
    6ba5f453be Documentation: Update links to DPDK documentation.
    7eeb92a344 Documentation: Use mail-archive.com URLs for openflow-discuss ML links.


* Mon Apr 07 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-17
- Merging redhat subtree [RH git: cf4bf8117e]
    Commit list:
    a3a7b7df13 Use the correct version in changelog


* Thu Apr 03 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-16
- Merging upstream branch-3.5 [RH git: 016e532d74]
    Commit list:
    d116d17fd2 ovsdb: raft: Fix cluster break down on leaving with some nodes down. (FDP-662)
    fb6195d835 ovsdb: raft: Add debug logs for role transition.
    158c592c50 ovsdb: raft: Fix multitasking overrun warning when there is no leader.


* Thu Apr 03 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-15
- Merging upstream branch-3.5 [RH git: 1d1bff6c83]
    Commit list:
    bb05933349 python: Disable check for globals with never reassigned names (F824).
    c4045edc2b ofproto-dpif: Fix spelling in comments and the support field macro.
    073a2a1611 checkpatch.py: Don't run subject checks in source-file mode.
    b6157a0366 rhel/systemd: Change owner recursively and also on /etc/openvswitch.


* Wed Mar 26 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-14
- Merging upstream branch-3.5 [RH git: 560ba67c02]
    Commit list:
    c46b1ef166 tests: ovsdb-idl: Fix flaky insert and delete tests.
    42d3148d62 python: stream: Fix unlink attempt for ptcp IP address.


* Fri Mar 21 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-13
- Merging upstream branch-3.5 [RH git: 280d901003]
    Commit list:
    4455941553 ofproto-dpif: Fix dp_hash mapping after select group modification. ()


* Tue Mar 18 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-12
- Merging redhat subtree [RH git: 39dbc86442]
    Commit list:
    1f4be55a70 Use usermod to add hugetlbfs group to openvswitch if rpm doesn't support it


* Tue Mar 18 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-11
- Merging upstream branch-3.5 [RH git: 8ff128c7e3]
    Commit list:
    2d05966ba1 tests: Disable rate limiting for tests parsing flow dumps from logs. ()


* Thu Mar 13 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-10
- Merging upstream branch-3.5 [RH git: b718729bae]
    Commit list:
    59a155c931 tests: Fix 'ICMP related with SNAT' test case in offload scenario.


* Wed Mar 12 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-9
- Merging upstream branch-3.5 [RH git: 9249932a8b]
    Commit list:
    d7536101fd github: Get sparse from the official GitHub mirror.


* Fri Feb 28 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-8
- Merging upstream branch-3.5 [RH git: 0f95f97bff]
    Commit list:
    0aa6a73d33 python: ovsdb-idl: Fix persist_uuid references.
    b11084dc7d python: ovsdb-idl: Handle inserts w/o changes.


* Wed Feb 26 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-7
- Merging upstream branch-3.5 [RH git: 094ea7f07c]
    Commit list:
    490d0377d9 ofproto-dpif-xlate: Fix source IP lookup for non-bridge ports.


* Wed Feb 26 2025 Open vSwitch CI <ovs-ci@redhat.com> - 3.5.0-6
- Merging redhat subtree [RH git: 6de369c595]
    Commit list:
    48fbd3b1cd Fix patch version management


* Fri Feb 21 2025 Timothy Redaelli <tredaelli@redhat.com> - 3.5.0-5
- Fix include.mk SHA_REF [RH git: 3ac369b288]


* Thu Feb 20 2025 Timothy Redaelli <tredaelli@redhat.com> - 3.5.0-4
- Add include.mk that points to official 3.5.0 [RH git: 2113566e39]


* Thu Feb 20 2025 Timothy Redaelli <tredaelli@redhat.com> - 3.5.0-3
- Use symlink for README.rst [RH git: 2596aeb960]


* Thu Feb 20 2025 Timothy Redaelli <tredaelli@redhat.com> - 3.5.0-2
- Add 'redhat/' from commit 'a57d7e61afd486bb49c0298ba6db7100b746669f' [RH git: b34281bfda]
    git-subtree-dir: redhat
    git-subtree-mainline: ff142cb3d8a3db5222abb3acb53eb953c8c0bead
    git-subtree-split: a57d7e61afd486bb49c0298ba6db7100b746669f


* Thu Feb 20 2025 Timothy Redaelli <tredaelli@redhat.com> - 3.5.0-1
- Remove redhat/ [RH git: ff142cb3d8]


