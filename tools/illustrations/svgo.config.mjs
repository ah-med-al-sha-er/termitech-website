export default {
  multipass: true,
  floatPrecision: 1,
  plugins: [
    {
      name: 'preset-default',
      params: {
        overrides: {
          cleanupIds: false,
          removeViewBox: false,
          mergePaths: false,
          convertShapeToPath: false,
          removeUnknownsAndDefaults: { keepRoleAttr: true },
          collapseGroups: false,
        },
      },
    },
  ],
};
