PORTNAME=	filterpy
DISTVERSION=	1.4.5
CATEGORIES=	devel python
MASTER_SITES=	PYPI
DISTNAME=	filterpy-${DISTVERSION}
DISTFILES=	${DISTNAME}.zip
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Python implementation of the Kalman filter
WWW=		https://github.com/rlabbe/filterpy

LICENSE=	MIT

USES=		python
USE_PYTHON=	flavors
NO_BUILD=	yes
NO_ARCH=	yes

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/filterpy && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/filterpy

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
