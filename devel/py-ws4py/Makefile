PORTNAME=	ws4py
DISTVERSION=	0.5.1
CATEGORIES=	devel python
MASTER_SITES=	PYPI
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

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/ws4py && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/ws4py

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
