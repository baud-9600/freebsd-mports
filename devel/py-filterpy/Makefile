PORTNAME=	filterpy
DISTVERSION=	1.4.5
CATEGORIES=	devel python
MASTER_SITES=	https://files.pythonhosted.org/packages/f6/1d/ac8914360460fafa1990890259b7fa5ef7ba4cd59014e782e4ab3ab144d8/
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

CHECKSUM=	sha256 4f2a4d39e4ea601b9ab42b2db08b5918a9538c168cff1c6895ae26646f3d73b1

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/filterpy && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/filterpy

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
