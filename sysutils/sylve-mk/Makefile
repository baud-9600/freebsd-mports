PORTNAME=	sylve-mk
DISTVERSION=	0.3.1.20261207
CATEGORIES=	sysutils
PORTREVISION=	1

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Lightweight GUI for managing bhyve, jails, ZFS, and networking (mk branch)
WWW=		https://sylve.io/

LICENSE=	BSD2CLAUSE
LICENSE_FILE=	${WRKSRC}/LICENSE

IGNORE_FreeBSD_14=	requires OpenZFS 2.3.0 or newer and nlsysevent(4)
ONLY_FOR_ARCHS=	aarch64 amd64

RUN_DEPENDS=	dnsmasq>0:dns/dnsmasq \
		qemu-img:emulators/qemu@tools \
		swtpm>0:sysutils/swtpm \
		virsh:devel/libvirt

.include <bsd.port.options.mk>
.if ${ARCH} == amd64
RUN_DEPENDS+=	bhyve-firmware>0:sysutils/bhyve-firmware
.elif ${ARCH} == aarch64
RUN_DEPENDS+=	u-boot-bhyve-arm64>0:sysutils/u-boot-bhyve-arm64
.endif

USES=		go:modules samba:run
USE_GITHUB=	yes
GH_ACCOUNT=	baud-9600
GH_PROJECT=	Sylve
GH_TAGNAME=	b92fed0

USE_RC_SUBR=	sylve
SUB_FILES=	pkg-message

# Keep the runtime paths of sysutils/sylve so the package drops in beside it.
ETCDIR=		${PREFIX}/etc/sylve

# tip carries the CSMWrap helper and the built frontend for the branch; the
# v0.3.1 release has only the frontend.
MASTER_SITES=	https://github.com/AlchemillaHQ/Sylve/releases/download/tip/:assets
DISTFILES=	CSMWrap.iso.gz:assets \
		CSMWrap-build-manifest.json:assets \
		sylve-web-assets.tar.gz:assets

# Neither CSMWrap file is an archive; both are copied into the tree as-is.
EXTRACT_ONLY=	${DISTFILES:NCSMWrap*:C/:.*//}

GO_TARGET=	./cmd/sylve

# This port tracks a branch, not a release, so the module graph is resolved at
# build time from the proxy instead of a GH_TUPLE vendor list: poudriere needs
# ALLOW_NETWORKING=yes, and a branch bump cannot rot 200 hand-made tuples.
do-build:
	@${MKDIR} ${WRKDIR}/bin
	cd ${WRKSRC} && ${SETENVI} ${WRK_ENV} ${MAKE_ENV} ${GO_ENV} \
		GOFLAGS=-mod=mod GOPROXY=https://proxy.golang.org \
		${GO_CMD} build -tags nosqlite -o ${WRKDIR}/bin/sylve ./cmd/sylve

post-extract:
	@${RM} -r ${WRKSRC}/internal/assets/web-files
	@${MV} ${WRKDIR}/web-files ${WRKSRC}/internal/assets/
	@${CP} ${DISTDIR}/CSMWrap.iso.gz ${DISTDIR}/CSMWrap-build-manifest.json ${WRKSRC}/internal/assets/csmwrap/

do-install:
	${MKDIR} ${STAGEDIR}${ETCDIR}
	${MKDIR} ${STAGEDIR}/var/db/sylve
	${INSTALL_PROGRAM} ${WRKDIR}/bin/sylve ${STAGEDIR}${PREFIX}/sbin/sylve
	${INSTALL_DATA} ${WRKSRC}/config.example.json ${STAGEDIR}${ETCDIR}/config.json.sample

.include <bsd.port.mk>
