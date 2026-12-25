PORTNAME=	http-ece
DISTVERSION=	1.2.3
CATEGORIES=	security python
MASTER_SITES=	https://files.pythonhosted.org/packages/91/16/ab7b1c0a1fe8bd96deefdb864de0837506f6618d786af5029c20dc4d1ce7/
DISTNAME=	http_ece-${DISTVERSION}
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Encrypted Content-Encoding for Web Push
WWW=		https://github.com/web-push-libs/encrypted-content-encoding

LICENSE=	MIT

USES=		python
USE_PYTHON=	flavors
NO_BUILD=	yes
NO_ARCH=	yes

RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}cryptography>0:security/py-cryptography@${PY_FLAVOR}

CHECKSUM=	sha256 c8189e4452769d3fd25f4bbaeeeb13338f64ee6fc1188bb8cd8a992a3c69acdd

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/http_ece && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/http_ece

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
