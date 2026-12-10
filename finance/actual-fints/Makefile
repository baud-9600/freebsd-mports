PORTNAME=	actual-fints
DISTVERSION=	0.2.0
PORTREVISION=	21
CATEGORIES=	finance
MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Import FinTS (HBCI) transactions into Actual Budget
WWW=		https://github.com/baud-9600/freebsd-mports

# Everything the port installs comes from files/, there is no distfile.
DISTFILES=	# none
NO_WRKSUBDIR=	yes
# Not ${WRKDIR}/actual-fints: SUB_FILES writes the wrapper to ${WRKDIR}/actual-fints
# and would collide with the work directory.
WRKSRC=		${WRKDIR}/src
LICENSE=	MIT
LICENSE_FILE=	${FILESDIR}/LICENSE

USES=		python
RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}fints>=5.0<6:finance/py-fints@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}actualpy>=0.23:finance/py-actualpy@${PY_FLAVOR}

NO_ARCH=	yes

SUB_FILES=	actual-fints actual-fints.periodic pkg-message

do-build:
	${MKDIR} ${WRKSRC}
	cd ${FILESDIR} && ${COPYTREE_SHARE} "actual_fints tests" ${WRKSRC}/
	cd ${WRKSRC} && ${PYTHON_CMD} -m unittest discover -s tests -t .

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}/actual_fints
	${INSTALL_DATA} ${FILESDIR}/actual_fints/*.py \
		${STAGEDIR}${PYTHON_SITELIBDIR}/actual_fints/
	${INSTALL_SCRIPT} ${WRKDIR}/actual-fints ${STAGEDIR}${PREFIX}/bin/actual-fints
	${MKDIR} ${STAGEDIR}${PREFIX}/etc/periodic/daily
	${INSTALL_SCRIPT} ${WRKDIR}/actual-fints.periodic \
		${STAGEDIR}${PREFIX}/etc/periodic/daily/actual-fints
	${INSTALL_DATA} ${FILESDIR}/actual-fints.json.sample \
		${STAGEDIR}${PREFIX}/etc/actual-fints.json.sample
	${MKDIR} ${STAGEDIR}/var/db/actual-fints

post-install:
	@${ECHO_CMD} "bin/actual-fints" >> ${TMPPLIST}
	@${ECHO_CMD} "etc/periodic/daily/actual-fints" >> ${TMPPLIST}
	@${ECHO_CMD} "@sample etc/actual-fints.json.sample" >> ${TMPPLIST}
	@${ECHO_CMD} "@dir /var/db/actual-fints" >> ${TMPPLIST}
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR}/actual_fints -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
