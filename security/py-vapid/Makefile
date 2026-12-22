PORTNAME=	vapid
DISTVERSION=	1.9.2
CATEGORIES=	security python
MASTER_SITES=	PYPI
DISTNAME=	py-vapid-${DISTVERSION}
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	VAPID key pair and JWT generation for Web Push
WWW=		https://github.com/mozilla-services/vapid

LICENSE=	MIT

USES=		python
USE_PYTHON=	flavors
NO_BUILD=	yes
NO_ARCH=	yes

RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}cryptography>0:security/py-cryptography@${PY_FLAVOR}

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC} && ${COPYTREE_DATA} py_vapid ${STAGEDIR}${PYTHON_SITELIBDIR}/py_vapid

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
