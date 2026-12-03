.DEFAULT_GOAL := help
SHELL = /usr/bin/env bash -o pipefail
.SHELLFLAGS = -ec

BINARY_NAME=t800-de
BINARY_NAME_GOBIN=t800-de

help:  ## Display this help
	@awk 'BEGIN {FS = ":.*##"; printf "\nUsage:\n  make \033[36m<target>\033[0m\n"} /^[a-zA-Z_0-9-]+:.*?##/ { printf "  \033[36m%-18s\033[33m %s\n", $$1, $$2 } /^##@/ { printf "\n\033[1m%s\033[0m\n", substr($$0, 5) } ' $(MAKEFILE_LIST)


##@ --| Utils |-------------------------------------------------------------------
	
showhelp: check-tools ## Show main help
	clear ; \
	go run ./cmd/t800-de -h; \

##@ --| T-800-DE |-----------------------------------------------------------------

.PHONY: t800-de-test t800-de-build t800-de-linux t800-de-cross
t800-de-test: ## Run T-800-DE unit and mocked AWS tests
	go test ./...

t800-de-build: ## Build the T-800-DE CLI for the current platform
	@mkdir -p bin
	go build -o bin/${BINARY_NAME_GOBIN} ./cmd/t800-de

t800-de-linux: ## Build T-800-DE for Linux amd64 and arm64
	@mkdir -p bin
	@release_version=$$(sed -n 's/^[[:space:]]*VERSION = "\(v[0-9.]*\)".*/\1/p' metadata/metadata.go); \
	if [[ -z "$$release_version" ]]; then echo "Could not determine release version from metadata/metadata.go" >&2; exit 1; fi; \
	CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -o "bin/${BINARY_NAME_GOBIN}-$$release_version-linux-amd64" -a -ldflags '-w -extldflags "-static"' ./cmd/t800-de; \
	CGO_ENABLED=0 GOOS=linux GOARCH=arm64 go build -o "bin/${BINARY_NAME_GOBIN}-$$release_version-linux-arm64" ./cmd/t800-de


t800-de-cross: ## Cross-compile T-800-DE for supported platforms
	@echo ""; \
	clear; \
	export RELEASE_VERSION=$$(grep -w metadata/metadata.go -e 'VERSION = "v[0-9]\.[0-9]\.[0-9]*"'); \
	export RELEASE_VERSION="$${RELEASE_VERSION//VERSION = /}"; \
	export RELEASE_VERSION="$${RELEASE_VERSION//\"/}"; \
	export RELEASE_VERSION="$$(echo "$$RELEASE_VERSION" | tr -d '\t')"; \
	printf "\n\033[36m --------------------------------------------------------\033[0m\n\n"; \
	printf "\n\033[36m --> Preparing CROSS Release Version... $$RELEASE_VERSION\033[0m\n\n"; \
	printf "\n\033[36m --------------------------------------------------------\033[0m\n\n"; \
	# printf " \033[36m--> Version to be released: \033[33m$$RELEASE_VERSION\033[0m\n"; \
	read -p "     Confirm ? [y/n]: " RESP; \
	if [[ $$RESP == "y" ]]; then\
		mkdir -p bin; \
		CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -o bin/${BINARY_NAME_GOBIN}-$$RELEASE_VERSION-linux-amd64 -a -ldflags '-w -extldflags "-static"' ./cmd/t800-de; \
		CGO_ENABLED=0 GOOS=linux GOARCH=arm64 go build -o bin/${BINARY_NAME_GOBIN}-$$RELEASE_VERSION-linux-arm64 ./cmd/t800-de; \
		CGO_ENABLED=0 GOOS=darwin GOARCH=amd64 go build -o bin/${BINARY_NAME_GOBIN}-$$RELEASE_VERSION-darwin-amd64 ./cmd/t800-de; \
		CGO_ENABLED=0 GOOS=darwin GOARCH=arm64 go build -o bin/${BINARY_NAME_GOBIN}-$$RELEASE_VERSION-darwin-arm64 ./cmd/t800-de; \
		CGO_ENABLED=0 GOOS=windows GOARCH=amd64 go build -o bin/${BINARY_NAME_GOBIN}-$$RELEASE_VERSION-windows-amd64.exe ./cmd/t800-de; \
		printf " \033[36mBuild completed!\033[0m\n"; \
	else\
		echo ""; \
	    printf " \033[36mCanceled!\033[0m\n"; \
		echo ""; \
	fi; \
	