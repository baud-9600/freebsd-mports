PORTNAME=	titlecase
DISTVERSION=	2.4.1
CATEGORIES=	textproc python
MASTER_SITES=	https://files.pythonhosted.org/packages/63/17/04d2d3e30e2bc5a3eefa1060b08e3fb628510440f938eaecabbe08976a26/
DISTNAME=	titlecase-${DISTVERSION}
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Title case a string
WWW=		https://github.com/ppannuto/python-titlecase

LICENSE=	MIT

USES=		python
USE_PYTHON=	flavors
NO_BUILD=	yes
NO_ARCH=	yes

CHECKSUM=	sha256 7d83a277ccbbda11a2944e78a63e5ccaf3d32f828c594312e4862f9a07f635f5

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/titlecase && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/titlecase

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
