\set ON_ERROR_STOP on

CREATE DATABASE wiremit_test;

\connect wiremit_test

\i /docker-entrypoint-initdb.d/01-schema.sql

\i /docker-entrypoint-initdb.d/02-sample_data.sql