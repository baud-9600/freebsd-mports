PORTNAME=	webpush
DISTVERSION=	2.0.3
CATEGORIES=	security python
MASTER_SITES=	https://files.pythonhosted.org/packages/41/ca/6e669bf676916d66c8c7adedc291e9a9758650f9d85ec040fda13e3c82f4/
DISTNAME=	pywebpush-${DISTVERSION}
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Web Push notifications client library
WWW=		https://github.com/web-push-libs/pywebpush

LICENSE=	MPL20

USES=		python
USE_PYTHON=	flavors
NO_BUILD=	yes
NO_ARCH=	yes

RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}aiohttp>0:www/py-aiohttp@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}cryptography>0:security/py-cryptography@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}http-ece>=1.1:security/py-http-ece@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}requests>0:www/py-requests@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}six>0:devel/py-six@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}vapid>=1.7:security/py-vapid@${PY_FLAVOR}

CHECKSUM=	sha256 584878e3c243e873a22db8895505d95715bc796ef74cc1b8fe99f596174161e3

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/pywebpush && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/pywebpush

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
