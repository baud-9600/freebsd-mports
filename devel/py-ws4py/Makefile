PORTNAME=	ws4py
DISTVERSION=	0.5.1
CATEGORIES=	devel python
MASTER_SITES=	https://files.pythonhosted.org/packages/53/20/4019a739b2eefe9282d3822ef6a225250af964b117356971bd55e274193c/
DISTNAME=	ws4py-${DISTVERSION}
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	WebSocket utilities for Python
WWW=		https://github.com/Lawouach/WebSocket-for-Python

LICENSE=	MIT

USES=		python
USE_PYTHON=	flavors
NO_BUILD=	yes
NO_ARCH=	yes

CHECKSUM=	sha256 29d073d7f2e006373e6a848b1d00951a1107eb81f3742952be905429dc5a5483

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/ws4py && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/ws4py

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
