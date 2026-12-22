PORTNAME=	searchbase-crawl-worker
DISTVERSION=	1.5.7
CATEGORIES=	www

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Playwright fetch worker for Searchbase
WWW=		https://github.com/coolapso/searchbase

LICENSE=	AGPLv3
LICENSE_FILE=	${FILESDIR}/LICENSE

RUN_DEPENDS=	chrome:www/chromium \
		${PYTHON_PKGNAMEPREFIX}playwright>=1.49:www/py-playwright \
		${PYTHON_PKGNAMEPREFIX}html2text>=0:textproc/py-html2text

USES=		python
USE_RC_SUBR=	searchbase_crawl_worker
NO_ARCH=	yes
NO_BUILD=	yes

SUB_LIST=	PYTHON_CMD=${PYTHON_CMD}

WORKER_HOMEDIR=	/var/db/searchbase-crawl-worker

do-install:
	@${MKDIR} ${STAGEDIR}${PREFIX}/share/searchbase-crawl-worker
	${INSTALL_SCRIPT} ${FILESDIR}/worker.py \
		${STAGEDIR}${PREFIX}/share/searchbase-crawl-worker/worker.py
	@${MKDIR} ${STAGEDIR}${WORKER_HOMEDIR}

.include <bsd.port.mk>
