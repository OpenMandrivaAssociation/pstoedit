%define	major 0
%define	libname	%mklibname pstoedit %{major}
%define oldlibp2edrvlplot %mklibname p2edrvlplot 0
%define oldlibp2edrvmagickpp %mklibname p2edrvmagick++ 0
%define oldlibp2edrvstd %mklibname p2edrvstd 0
%define oldlibp2edrvpptx %mklibname p2edrvpptx 0
%define	devname	%mklibname pstoedit -d

Summary:	Translates PostScript/PDF graphics into other vector formats
Name:		pstoedit
Version:	4.5
Release:	1
License:	GPLv2+
Group:		Graphics
Url:		https://github.com/woglu/pstoedit
# Upstream git tag. The release tarball is no longer published on SourceForge.
Source0:	https://github.com/woglu/pstoedit/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
Source100:	%{name}.rpmlintrc
Patch0:		pstoedit-fix-locating-ImageMagick.patch
# 4.5 looks for HAVE_DLFCN_H, which configure no longer defines, then
# includes the Windows direct.h on Linux. Plugin loading uses dirent.
Patch1:		pstoedit-4.4-dirent.patch
BuildRequires:	autoconf
BuildRequires:	automake
BuildRequires:	autoconf-archive
BuildRequires:	make
# Cooker autoreconf runs slibtoolize. LT_INIT comes from slibtool.m4,
# which lives in /usr/share/slibtool and is not on aclocal's default path.
BuildRequires:	slibtool
BuildRequires:	bison
BuildRequires:	ghostscript
BuildRequires:	plotutils-devel
BuildRequires:	pkgconfig(MagickCore)
BuildRequires:	pkgconfig(Magick++)
BuildRequires:	pkgconfig(libzip)
BuildRequires:	pkgconfig(libpng)
BuildRequires:	imagemagick
# For GUI
BuildRequires:	qmake-qt6
BuildRequires:	cmake(Qt6Core)
BuildRequires:	cmake(Qt6Gui)
BuildRequires:	cmake(Qt6Network)
BuildRequires:	cmake(Qt6Concurrent)
BuildRequires:	cmake(Qt6Widgets)

# not compatible
BuildConflicts:	ming-devel

%description
pstoedit translates PostScript and PDF graphics into other vector formats.
Currently pstoedit can generate the following formats:

	- Tgif .obj format (for tgif version >= 3)
	- fig format for xfig
	- pdf Adobe Portable Document Format
	- gnuplot format
	- Flattened PostScript (with or without Bezier curves)
	- DXF - CAD exchange format
	- LWO - LightWave 3D
	- RIB - RenderMan
	- RPL - Real3D
	- Idraw format (a special format of EPS that Idraw can read)
	- Tcl/Tk
	- HPGL
	- AI - Adobe Illustrator Format (based on ps2ai.ps, not a real pstoedit)
	- WMF - Windows Meta Files
	- PIC format for troff/groff
	- MetaPost format per usage with TeX/LaTeX
	- LaTeX2e picture
	- Kontour
	- GNU Metafile (plotutils/libplot)
	- Sketch (http://sketch.sourceforge.net)
	- Mathematica
	- trough ImageMagick to any format supported by ImageMagick

%package -n	%{libname}
Summary:	Pstoedit libraries
Group:		System/Libraries
%rename	%{oldlibp2edrvlplot}
%rename %{oldlibp2edrvmagickpp}
%rename %{oldlibp2edrvstd}
%rename %{oldlibp2edrvpptx}

%description -n	%{libname}
This package contains a shared library for %{name}.

%package gui
Summary:	Graphical user interface for pstoedit
Group:		Graphics
Requires:	%{name} = %{EVRD}

%description gui
Graphical user interface for pstoedit, a PostScript/PDF to
vector graphics converter

%package -n	%{devname}
Summary:	Development libraries and header files for pstoedit development
Group:		Development/C
Provides:	%{name}-devel = %{EVRD}
Requires:	%{libname} = %{EVRD}
Conflicts:	%{_lib}pstoedit0 < 3.62-3

%description -n	%{devname}
If you want to create applications that will use pstoedit code or
APIs, you'll need to install these packages as well as pstoedit. This
additional package isn't necessary if you simply want to use pstoedit.

%prep
%autosetup -p1
# Cooker Qt's qmake is qmake-qt6. Do this before autoreconf so the
# generated configure looks for that name.
sed -i -e 's,qmake6,qmake-qt6,g' configure.ac QT/PstoeditQtGui/Makefile.am
# Without this, automake dies with "Libtool library used but 'LIBTOOL' is undefined".
export ACLOCAL_PATH="/usr/share/slibtool${ACLOCAL_PATH:+:$ACLOCAL_PATH}"
sh ./autogen.sh
# The git tag does not ship the generated manual. A full TeX rebuild
# is not required; latex2man writes the man page after the binary exists.
%configure --disable-docs

%build
%make_build
export PATH=%{_qtdir}/bin:${PATH}
cd QT/PstoeditQtGui
%make_build GUI || :
sed -i -e 's,\.\./\.\./\.\./,../../,g' Makefile.qt
%make_build -f Makefile.qt

# Man page only. latex2man does not need TeX for the -M output.
# version.tex comes from configure; the help fragments come from the binary.
# The Qt GUI build above leaves the shell in QT/PstoeditQtGui.
(
	cd %{_builddir}/%{name}-%{version}/doc
	../src/pstoedit -doculong | grep -v "DLL interface" > generalhelplong.tex
	../src/pstoedit -docushort | grep -v "DLL interface" > generalhelpshort.tex
	../src/pstoedit -dumphelp | grep -v "DLL interface" | sed -e 's/_/\\_/g' -e 's/>=/$>=$ /g' > driverhelp.tex
	perl -I. latex2man.local -t pstoedit.trans -M pstoedit.tex pstoedit.1
)

%install
%make_install
install -m644 doc/pstoedit.1 -D %{buildroot}%{_mandir}/man1/pstoedit.1

cd QT/PstoeditQtGui
install -m755 PstoeditQtGui %{buildroot}%{_bindir}
for size in 16 22 24 32 44 48 64 72 96 128; do
	mkdir -p %{buildroot}%{_datadir}/icons/hicolor/${size}x${size}/apps
	convert *.ico -gravity center -scale ${size}x${size} -extent ${size}x${size} %{buildroot}%{_datadir}/icons/hicolor/${size}x${size}/apps/%{name}.png
done

%files
%doc doc/changelog.htm README.md doc/pstoedit.linux.prerequisites.md
%doc examples
%{_bindir}/pstoedit
%{_datadir}/pstoedit
%{_mandir}/man1/*.1*

%files -n %{libname}
%{_libdir}/libpstoedit.so.%{major}*
%dir %{_libdir}/pstoedit
%{_libdir}/pstoedit/libp2edrvlplot.so
%{_libdir}/pstoedit/libp2edrvmagick++.so
%{_libdir}/pstoedit/libp2edrvstd.so
%{_libdir}/pstoedit/libp2edrvpptx.so

%files -n %{devname}
%doc %{_docdir}/pstoedit
%{_includedir}/pstoedit
%{_libdir}/*.so
%{_libdir}/pkgconfig/*.pc

%files gui
%{_bindir}/PstoeditQtGui
%{_datadir}/applications/PstoeditQtGui.desktop
%{_datadir}/icons/hicolor/*/apps/%{name}.png
