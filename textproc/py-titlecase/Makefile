PORTNAME=	titlecase
DISTVERSION=	2.4.1
CATEGORIES=	textproc python
MASTER_SITES=	PYPI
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

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/titlecase && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/titlecase

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
